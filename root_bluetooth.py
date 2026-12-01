import difflib
import os
import re
import time

import numpy as np
import serial
import sounddevice as sd
from faster_whisper import WhisperModel


# ============================================================
# ROOT VOICE CONTROLLER (DIRECT SERIAL / COM11)
# ============================================================

print("=" * 50)
print("          ROOT VOICE CONTROLLER")
print("=" * 50)


# ============================================================
# CONFIGURATION
# ============================================================

MIC_DEVICE = 1
SERIAL_PORT = "COM11"
BAUD_RATE = 115200

SAMPLE_RATE = 16000
CHANNELS = 1
RECORD_SECONDS = 3

# base.en = best accuracy/speed balance for English voice commands
WHISPER_MODEL = "base.en"
COMPUTE_TYPE = "int8"

MIN_RMS = 0.0015

WHISPER_INITIAL_PROMPT = (
    "Robot voice commands: forward, backward, left, right, stop, "
    "sit, stand up, up, stretch, down, dance, shake, hi, hello, wave, "
    "temperature, humidity, gas, smoke, status, exit."
)

HALLUCINATION_PHRASES = {
    "thank you",
    "thank you for watching",
    "thanks for watching",
    "subscribe",
    "you",
    "bye",
    "subtitles by",
}


# ============================================================
# COMMAND MAP (matches esp32/root_robot/root_robot.ino)
# ============================================================

COMMAND_PHRASES = [
    ("exit program", "EXIT"),
    ("quit program", "EXIT"),
    ("shutdown root", "EXIT"),
    ("stop robot", "STOP"),
    ("don't move", "STOP"),
    ("do not move", "STOP"),
    ("move forward", "FORWARD"),
    ("go forward", "FORWARD"),
    ("walk forward", "FORWARD"),
    ("go ahead", "FORWARD"),
    ("move backward", "BACKWARD"),
    ("go backward", "BACKWARD"),
    ("walk backward", "BACKWARD"),
    ("move back", "BACKWARD"),
    ("go back", "BACKWARD"),
    ("turn left", "LEFT"),
    ("move left", "LEFT"),
    ("go left", "LEFT"),
    ("turn right", "RIGHT"),
    ("move right", "RIGHT"),
    ("go right", "RIGHT"),
    ("sit down", "SIT"),
    ("stand up", "UP"),
    ("get up", "UP"),
    ("wake up", "UP"),
    ("lay down", "DOWN"),
    ("lie down", "DOWN"),
    ("do a dance", "DANCE"),
    ("shake hands", "SHAKE"),
    ("hi robot", "HI"),
    ("hello robot", "HI"),
    ("say hi", "HI"),
    ("say hello", "HI"),
    ("gas level", "GAS"),
    ("sensor status", "STATUS"),
    ("show sensors", "STATUS"),
    ("forward", "FORWARD"),
    ("forword", "FORWARD"),
    ("backward", "BACKWARD"),
    ("reverse", "BACKWARD"),
    ("back", "BACKWARD"),
    ("left", "LEFT"),
    ("right", "RIGHT"),
    ("wright", "RIGHT"),
    ("stop", "STOP"),
    ("halt", "STOP"),
    ("freeze", "STOP"),
    ("sit", "SIT"),
    ("stand", "UP"),
    ("up", "UP"),
    ("stretch", "DOWN"),
    ("down", "DOWN"),
    ("dance", "DANCE"),
    ("shake", "SHAKE"),
    ("hello", "HI"),
    ("wave", "HI"),
    ("hi", "HI"),
    ("high", "HI"),
    ("hey", "HI"),
    ("temperature", "TEMP"),
    ("temp", "TEMP"),
    ("humidity", "HUMIDITY"),
    ("moisture", "HUMIDITY"),
    ("smoke", "GAS"),
    ("gas", "GAS"),
    ("sensors", "STATUS"),
    ("sensor", "STATUS"),
    ("status", "STATUS"),
    ("exit", "EXIT"),
    ("quit", "EXIT"),
]

FUZZY_WORDS = {
    "forward": "FORWARD",
    "backward": "BACKWARD",
    "left": "LEFT",
    "right": "RIGHT",
    "stop": "STOP",
    "sit": "SIT",
    "stand": "UP",
    "stretch": "DOWN",
    "down": "DOWN",
    "dance": "DANCE",
    "shake": "SHAKE",
    "hello": "HI",
    "wave": "HI",
    "temperature": "TEMP",
    "humidity": "HUMIDITY",
    "moisture": "HUMIDITY",
    "smoke": "GAS",
    "status": "STATUS",
    "sensor": "STATUS",
}


# ============================================================
# DISPLAY COMMANDS
# ============================================================

def show_commands():
    print()
    print("ROOT COMMANDS")
    print("-" * 35)
    for command in [
        "Move forward",
        "Move backward",
        "Turn left",
        "Turn right",
        "Stop",
        "Sit",
        "Stand up",
        "Stretch / Down",
        "Say hi / Wave",
        "Dance",
        "Shake",
        "Temperature",
        "Humidity",
        "Gas",
        "Status",
    ]:
        print("  " + command)
    print()
    print("Say 'exit program' to quit.")
    print("-" * 35)


# ============================================================
# NORMALIZE & FIND COMMAND
# ============================================================

def normalize_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def find_command(text):
    text = normalize_text(text)
    if not text or text in HALLUCINATION_PHRASES:
        return None

    words = text.split()
    if len(words) >= 2 and all(w == words[0] for w in words):
        text = words[0]
        words = [text]

    for phrase, command in COMMAND_PHRASES:
        if re.search(rf"\b{re.escape(phrase)}\b", text):
            return command

    best_match = None
    best_score = 0.0
    for word in words:
        for target, command in FUZZY_WORDS.items():
            score = difflib.SequenceMatcher(None, word, target).ratio()
            if score > best_score:
                best_score = score
                best_match = command

    if best_score >= 0.78:
        return best_match

    return None


# ============================================================
# AUDIO & WHISPER HELPERS
# ============================================================

def record_audio():
    try:
        print()
        print("Listening...")
        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            device=MIC_DEVICE,
        )
        sd.wait()
        return audio.flatten()
    except Exception as e:
        print()
        print("AUDIO ERROR:")
        print(e)
        return None


def process_audio(audio):
    if audio is None or len(audio) == 0:
        return None

    audio = audio.astype(np.float32)
    audio = audio - np.mean(audio)

    rms = float(np.sqrt(np.mean(audio ** 2)))
    print("Audio RMS:", round(rms, 6))

    if rms < MIN_RMS:
        print("Nothing detected.")
        return None

    max_value = float(np.max(np.abs(audio)))
    if max_value > 0:
        audio = audio / max_value

    return np.clip(audio, -1.0, 1.0).astype(np.float32)


def transcribe(model, audio):
    try:
        print("Recognizing...")
        segments, _ = model.transcribe(
            audio,
            language="en",
            task="transcribe",
            beam_size=1,
            best_of=3,
            temperature=0.0,
            initial_prompt=WHISPER_INITIAL_PROMPT,
            condition_on_previous_text=False,
            compression_ratio_threshold=2.4,
            log_prob_threshold=-1.0,
            no_speech_threshold=0.6,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 300},
        )
        text = " ".join(segment.text for segment in segments)
        return normalize_text(text)
    except Exception as e:
        print()
        print("WHISPER ERROR:")
        print(e)
        return ""


def send_command(esp32, command):
    try:
        esp32.write((command + "\n").encode("utf-8"))
        esp32.flush()
        print()
        print(">>> ESP32:", command)
    except Exception as e:
        print("Serial error:", e)


# ============================================================
# MAIN
# ============================================================

def main():
    print()
    print("Loading Faster-Whisper...")
    print("Model:", WHISPER_MODEL)

    try:
        model = WhisperModel(
            WHISPER_MODEL,
            device="cpu",
            compute_type=COMPUTE_TYPE,
            cpu_threads=os.cpu_count() or 4,
            num_workers=1,
        )
        print("Whisper loaded successfully.")
    except Exception as e:
        print()
        print("ERROR: Could not load Whisper.")
        print(e)
        raise SystemExit(1)

    print()
    print("Testing microphone...")
    try:
        test_audio = sd.rec(
            int(1 * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            device=MIC_DEVICE,
        )
        sd.wait()
        test_audio = test_audio.flatten()
        rms = float(np.sqrt(np.mean(test_audio ** 2)))
        peak = float(np.max(np.abs(test_audio)))
        print("Microphone:", MIC_DEVICE)
        print("RMS :", round(rms, 6))
        print("Peak:", round(peak, 6))
        if rms < MIN_RMS:
            print("WARNING: Microphone signal is very quiet. Speak closer.")
        else:
            print("Microphone OK.")
    except Exception as e:
        print()
        print("MICROPHONE ERROR")
        print(e)
        raise SystemExit(1)

    print()
    print("Connecting to ESP32...")
    print("Port:", SERIAL_PORT)
    try:
        esp32 = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("ROOT ESP32 connected.")
    except Exception as e:
        print()
        print("ESP32 CONNECTION ERROR")
        print(e)
        print()
        print("Check:")
        print("1. ESP32 is connected")
        print("2. COM port is correct")
        print("3. Arduino Serial Monitor is closed")
        raise SystemExit(1)

    show_commands()
    print()
    print("ROOT READY")
    print("=" * 50)

    send_command(esp32, "STOP")
    time.sleep(1)

    try:
        while True:
            audio = record_audio()
            audio = process_audio(audio)
            if audio is None:
                continue

            text = transcribe(model, audio)
            if not text:
                print("Nothing detected.")
                continue

            print()
            print("Recognized:", text)

            command = find_command(text)
            if command == "EXIT":
                print()
                print("Stopping ROOT...")
                send_command(esp32, "STOP")
                break

            if command is not None:
                send_command(esp32, command)
            else:
                print("No valid ROOT command detected.")

            time.sleep(0.1)

    except KeyboardInterrupt:
        print()
        print("ROOT interrupted by user.")
    finally:
        print()
        print("Stopping motors...")
        try:
            send_command(esp32, "STOP")
        except Exception:
            pass
        try:
            esp32.close()
        except Exception:
            pass
        print("ESP32 disconnected.")
        print("ROOT stopped.")


if __name__ == "__main__":
    main()
