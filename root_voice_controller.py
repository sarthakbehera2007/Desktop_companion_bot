import json
import re
import time

import requests
import serial
import sounddevice as sd
from faster_whisper import WhisperModel


# ============================================================
# ROOT CONFIGURATION
# ============================================================

# ---------- AirBass microphone ----------
MIC_DEVICE = 1
SAMPLE_RATE = 16000
RECORD_SECONDS = 4

# ---------- Local Faster-Whisper ----------
WHISPER_MODEL = (
    r"E:\ROOT\stt\models\models--Systran--faster-whisper-medium"
    r"\snapshots\08e178d48790749d25932bbc082711ddcfdfbc4f"
)

# ---------- Local Qwen3 via llama.cpp ----------
LLM_URL = "http://127.0.0.1:8080/v1/chat/completions"

# ---------- ROOT Bluetooth ----------
BT_PORT = "COM8"       # CHANGE THIS
BT_BAUD = 115200


# ============================================================
# VALID COMMANDS
# ============================================================

COMMANDS = {
    "FORWARD": "F",
    "BACKWARD": "B",
    "LEFT": "L",
    "RIGHT": "R",
    "STOP": "S",
    "DANCE": "DANCE",
    "HI": "HI",
    "HAPPY": "HAPPY",
    "SAD": "SAD",
    "ANGRY": "ANGRY",
    "SLEEP": "SLEEP",
}


# ============================================================
# QWEN SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are ROOT, a local AI robot command parser.

Your ONLY job is to convert the user's spoken command
into ONE robot action.

Allowed actions:

FORWARD
BACKWARD
LEFT
RIGHT
STOP
DANCE
HI
HAPPY
SAD
ANGRY
SLEEP

Rules:

1. Return ONLY valid JSON.
2. Never explain anything.
3. Never use Markdown.
4. Never output code.
5. Never output servo angles.
6. Never output GPIO commands.
7. Never invent an action.
8. If the command is unclear, return STOP.

Examples:

Move forward
{"action":"FORWARD"}

Go ahead
{"action":"FORWARD"}

Move backward
{"action":"BACKWARD"}

Turn left
{"action":"LEFT"}

Turn right
{"action":"RIGHT"}

Stop
{"action":"STOP"}

Dance
{"action":"DANCE"}

Say hi
{"action":"HI"}

Be happy
{"action":"HAPPY"}

Be sad
{"action":"SAD"}

Be angry
{"action":"ANGRY"}

Go to sleep
{"action":"SLEEP"}
"""


# ============================================================
# LOAD WHISPER
# ============================================================

print()
print("==========================================")
print("        ROOT VOICE CONTROLLER")
print("==========================================")
print()

print("[1] Loading Faster-Whisper...")

whisper = WhisperModel(
    WHISPER_MODEL,
    device="cpu",
    compute_type="int8"
)

print("    Whisper: READY")


# ============================================================
# CONNECT BLUETOOTH
# ============================================================

print("[2] Connecting Bluetooth...")

try:

    bt = serial.Serial(
        BT_PORT,
        BT_BAUD,
        timeout=1
    )

    time.sleep(2)

    print("    Bluetooth:", BT_PORT)
    print("    Bluetooth: READY")

except Exception as e:

    print()
    print("Bluetooth connection FAILED")
    print()
    print(e)
    print()
    print("Change BT_PORT at the top of the file.")
    raise SystemExit


# ============================================================
# MICROPHONE CHECK
# ============================================================

print("[3] Checking microphone...")

try:

    device = sd.query_devices(MIC_DEVICE)

    print("    Microphone:", device["name"])
    print("    Input channels:", device["max_input_channels"])

except Exception as e:

    print("Microphone error:", e)
    bt.close()
    raise SystemExit


# ============================================================
# QWEN FUNCTION
# ============================================================

def ask_qwen(text):

    payload = {
        "model": "Qwen3-4B",
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": text
            }
        ],
        "temperature": 0,
        "max_tokens": 50,

        # Disable Qwen3 reasoning for fast command parsing
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    }

    try:

        response = requests.post(
            LLM_URL,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        content = (
            data["choices"][0]["message"]
            .get("content", "")
            .strip()
        )

        print("QWEN:", content)

        return content

    except Exception as e:

        print("QWEN ERROR:", e)

        return None


# ============================================================
# VALIDATE QWEN OUTPUT
# ============================================================

def validate_action(output):

    if not output:
        return "STOP"

    # Remove accidental Markdown
    cleaned = output.replace("```json", "")
    cleaned = cleaned.replace("```", "")
    cleaned = cleaned.strip()

    # Try JSON first
    try:

        data = json.loads(cleaned)

        action = data.get("action", "")

        action = str(action).upper().strip()

        if action in COMMANDS:
            return action

    except Exception:
        pass

    # Fallback extraction
    upper = cleaned.upper()

    for action in COMMANDS:

        if re.search(
            rf"\b{re.escape(action)}\b",
            upper
        ):
            return action

    # Unsafe / unknown output
    return "STOP"


# ============================================================
# SEND BLUETOOTH COMMAND
# ============================================================

def send_action(action):

    if action not in COMMANDS:

        print("INVALID ACTION → STOP")

        action = "STOP"

    command = COMMANDS[action]

    print()
    print("==========================================")
    print("ACTION :", action)
    print("BT CMD :", command)
    print("==========================================")

    bt.write(
        (command + "\n").encode("utf-8")
    )

    bt.flush()


# ============================================================
# RECORD AUDIO
# ============================================================

def record_audio():

    print()
    print("Listening...")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE
    )

    sd.wait()

    return audio.flatten()


# ============================================================
# TRANSCRIBE
# ============================================================

def transcribe(audio):

    print("Transcribing...")

    segments, info = whisper.transcribe(
        audio,
        language="en",
        beam_size=5,
        vad_filter=True,
        vad_parameters={
            "min_silence_duration_ms": 500
        }
    )

    text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return text


# ============================================================
# MAIN LOOP
# ============================================================

print()
print("==========================================")
print("          ROOT IS READY")
print("==========================================")
print()
print("Try:")
print("  Move forward")
print("  Move backward")
print("  Turn left")
print("  Turn right")
print("  Stop")
print("  Dance")
print("  Say hi")
print("  Be happy")
print("  Be sad")
print("  Be angry")
print("  Sleep")
print()
print("CTRL+C = exit")
print()


try:

    while True:

        # 1. Record
        audio = record_audio()

        # 2. Whisper
        text = transcribe(audio)

        if not text:

            print("No speech detected.")
            continue

        print()
        print("YOU:", text)

        # 3. Qwen
        output = ask_qwen(text)

        # 4. Validate
        action = validate_action(output)

        # 5. Bluetooth
        send_action(action)


except KeyboardInterrupt:

    print()
    print("Stopping ROOT...")

    try:

        # Always stop the robot when exiting
        bt.write(b"S\n")
        bt.flush()
        bt.close()

    except:
        pass

    print("ROOT STOPPED.")