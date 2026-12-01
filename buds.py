import difflib
import os
import re
import time

import numpy as np
import serial
import serial.tools.list_ports
import sounddevice as sd
from faster_whisper import WhisperModel


# ============================================================
# ROOT SAFE - AIRDOPES 111v2 VOICE CONTROLLER
# ============================================================


# ============================================================
# CONFIGURATION
# ============================================================

# Preferred Bluetooth COM port.
# If this fails, the program will scan Bluetooth COM ports.
PREFERRED_BLUETOOTH_COM = "COM20"

BAUD_RATE = 115200

# Whisper ("base.en" is faster and more accurate for English commands)
WHISPER_MODEL = "base.en"
COMPUTE_TYPE = "int8"

# Audio
SAMPLE_RATE = 16000
RECORD_SECONDS = 3.0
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
# ALLOWED ROBOT COMMANDS (matches esp32/root_robot/root_robot.ino)
# ============================================================

ALLOWED_COMMANDS = {
    "FORWARD",
    "BACKWARD",
    "LEFT",
    "RIGHT",
    "STOP",
    "SIT",
    "UP",
    "DOWN",
    "DANCE",
    "SHAKE",
    "HI",
    "TEMP",
    "HUMIDITY",
    "GAS",
    "STATUS",
}

# Ordered from most specific multi-word phrases to single words / aliases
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
    ("come forward", "FORWARD"),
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
    ("shake yourself", "SHAKE"),
    ("hi robot", "HI"),
    ("hello robot", "HI"),
    ("say hi", "HI"),
    ("say hello", "HI"),
    ("gas level", "GAS"),
    ("sensor status", "STATUS"),
    ("show sensors", "STATUS"),
    ("show sensor", "STATUS"),
    # Single words & common Whisper homophones
    ("forward", "FORWARD"),
    ("forword", "FORWARD"),
    ("ahead", "FORWARD"),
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
    ("seat", "SIT"),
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
# FIND AIRDOPES MICROPHONE (WITH FALLBACK)
# ============================================================

def find_airdopes():
    print()
    print("Searching for Airdopes 111v2 microphone...")
    print()

    devices = sd.query_devices()

    for keyword, label in [
        ("airdopes 111v2", "Airdopes 111v2 microphone"),
        ("airdopes", "Airdopes microphone"),
    ]:
        for index, device in enumerate(devices):
            name = device["name"].lower()
            if device["max_input_channels"] > 0 and keyword in name:
                print(f"[FOUND] {label} device={index}")
                print(f"[DEVICE] {device['name']}")
                return index

    return None


def show_input_devices():
    print()
    print("Available INPUT devices:")
    print("--------------------------------------------")

    devices = sd.query_devices()
    for index, device in enumerate(devices):
        if device["max_input_channels"] > 0:
            print(f"{index}: {device['name']}")

    print("--------------------------------------------")
    print()


def select_microphone():
    device_index = find_airdopes()
    if device_index is not None:
        return device_index

    print("Airdopes 111v2 microphone not found.")
    show_input_devices()

    choice = input(
        "Enter microphone device number (or press Enter for default): "
    ).strip()

    if choice == "":
        print("[INFO] Using system default microphone.")
        return None

    try:
        return int(choice)
    except ValueError:
        print("[WARN] Invalid device number, using system default.")
        return None


# ============================================================
# LOAD WHISPER
# ============================================================

def load_whisper():
    print()
    print("Loading Faster-Whisper...")
    print(f"Model: {WHISPER_MODEL} ({COMPUTE_TYPE})")

    try:
        model = WhisperModel(
            WHISPER_MODEL,
            device="cpu",
            compute_type=COMPUTE_TYPE,
            cpu_threads=os.cpu_count() or 4,
            num_workers=1,
        )
        print("Whisper loaded.")
        return model

    except Exception as error:
        print()
        print("ERROR: Could not load Whisper.")
        print(error)
        raise SystemExit(1)


# ============================================================
# LIST BLUETOOTH COM PORTS
# ============================================================

def get_bluetooth_ports():
    ports = []
    try:
        for port in serial.tools.list_ports.comports():
            description = port.description.lower()
            if (
                "bluetooth" in description
                or "standard serial over bluetooth" in description
            ):
                ports.append(port.device)
    except Exception as error:
        print("[PORT SCAN ERROR]", error)

    return ports


# ============================================================
# TEST BLUETOOTH PORT
# ============================================================

def test_bluetooth_port(port):
    print()
    print("--------------------------------------------")
    print(f"Testing Bluetooth {port}")
    print("--------------------------------------------")

    try:
        ser = serial.Serial(
            port=port,
            baudrate=BAUD_RATE,
            timeout=1,
            write_timeout=1,
        )
        time.sleep(1)
        print(f"[OPEN] {port}")

        try:
            ser.reset_input_buffer()
            ser.reset_output_buffer()
        except Exception:
            pass

        try:
            ser.write(b"PING\n")
            ser.flush()
            print("[SEND] PING")
        except Exception as error:
            print(f"[WRITE FAILED] {port}: {error}")
            try:
                ser.close()
            except Exception:
                pass
            return None

        time.sleep(0.8)

        response = b""
        try:
            response = ser.read_all()
        except Exception:
            pass

        if response:
            print("[RESPONSE]", response)
            if b"PONG" in response.upper():
                print(f"[SUCCESS] ESP32 found on {port}")
                return ser

        print(f"[NO PONG] {port}")
        try:
            ser.close()
        except Exception:
            pass
        return None

    except Exception as error:
        print(f"[OPEN FAILED] {port}: {error}")
        return None


# ============================================================
# CONNECT ESP32
# ============================================================

def connect_esp32():
    print()
    print("Connecting to ESP32...")
    print()
    print(f"Preferred Bluetooth COM: {PREFERRED_BLUETOOTH_COM}")

    ser = test_bluetooth_port(PREFERRED_BLUETOOTH_COM)
    if ser is not None:
        print()
        print(f"[CONNECTED] ESP32 Bluetooth on {PREFERRED_BLUETOOTH_COM}")
        return ser

    print()
    print("[INFO] Preferred port failed.")
    print("[INFO] Scanning Bluetooth COM ports...")

    ports = [p for p in get_bluetooth_ports() if p != PREFERRED_BLUETOOTH_COM]
    if not ports:
        print()
        print("No Bluetooth COM ports found.")
        print("Check Windows Bluetooth pairing and ESP32 Bluetooth.")
        raise SystemExit(1)

    print()
    print("Bluetooth ports found:")
    for port in ports:
        print(f"  {port}")

    for port in ports:
        ser = test_bluetooth_port(port)
        if ser is not None:
            print()
            print("============================================")
            print(f"ESP32 CONNECTED: {port}")
            print("============================================")
            return ser

    print()
    print("============================================")
    print("ESP32 BLUETOOTH CONNECTION FAILED")
    print("============================================")
    print()
    print("No Bluetooth COM port responded to PING.")
    print()
    print("Check:")
    print("1. ESP32 Bluetooth is running")
    print("2. ESP32 is paired in Windows")
    print("3. Bluetooth Serial SPP is available")
    print("4. ESP32 code replies PING -> PONG")
    print()
    raise SystemExit(1)


# ============================================================
# TEXT NORMALIZATION & VOICE -> COMMAND
# ============================================================

def normalize_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def convert_voice_to_command(text):
    text = normalize_text(text)
    if not text or text in HALLUCINATION_PHRASES:
        return None

    # Collapse repeated identical words (e.g., "stop stop" -> "stop")
    words = text.split()
    if len(words) >= 2 and all(w == words[0] for w in words):
        text = words[0]
        words = [text]

    # Word-boundary phrase matching (ordered most-specific first)
    for phrase, command in COMMAND_PHRASES:
        if re.search(rf"\b{re.escape(phrase)}\b", text):
            return command

    # Fuzzy fallback on individual spoken words
    best_cmd = None
    best_score = 0.0
    for word in words:
        for target, command in FUZZY_WORDS.items():
            score = difflib.SequenceMatcher(None, word, target).ratio()
            if score > best_score:
                best_score = score
                best_cmd = command

    if best_score >= 0.78:
        return best_cmd

    return None


# ============================================================
# RECORD & PREPROCESS AUDIO
# ============================================================

def record_audio(device_index):
    print()
    print("Listening... Speak now.")

    try:
        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            device=device_index,
        )
        sd.wait()
        return audio.flatten()

    except Exception as error:
        print()
        print("MICROPHONE ERROR")
        print("--------------------------------------------")
        print(error)
        print("--------------------------------------------")
        return None


def preprocess_audio(audio):
    if audio is None or len(audio) == 0:
        return None

    audio = audio.astype(np.float32)
    audio = audio - np.mean(audio)

    rms = float(np.sqrt(np.mean(audio ** 2)))
    if rms < MIN_RMS:
        return None

    peak = float(np.max(np.abs(audio)))
    if peak > 0:
        audio = audio / peak

    return np.clip(audio, -1.0, 1.0).astype(np.float32)


# ============================================================
# SPEECH TO TEXT
# ============================================================

def speech_to_text(model, audio):
    if audio is None:
        return ""

    try:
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

    except Exception as error:
        print()
        print("WHISPER ERROR")
        print(error)
        return ""


# ============================================================
# SEND COMMAND
# ============================================================

def send_command(esp32, command):
    if command not in ALLOWED_COMMANDS:
        print("[BLOCKED] Invalid command:", command)
        return False

    try:
        packet = command + "\n"
        print()
        print(f">>> Sending: {command}")

        esp32.write(packet.encode("utf-8"))
        esp32.flush()

        print(f">>> ESP32: {command}")

        time.sleep(0.15)
        try:
            reply = esp32.read_all().decode("utf-8", errors="ignore").strip()
            if reply:
                print(f"<<< ESP32 REPLY: {reply}")
        except Exception:
            pass

        return True

    except Exception as error:
        print()
        print("BLUETOOTH SEND ERROR")
        print(error)
        print()
        print("[INFO] Bluetooth connection may have failed.")
        return False


# ============================================================
# MAIN
# ============================================================

def main():
    print()
    print("============================================")
    print("        ROOT SAFE VOICE CONTROL")
    print("============================================")
    print()
    print("Microphone -> Faster-Whisper (base.en) -> Safe parser -> ESP32 Bluetooth")
    print()
    print("============================================")

    audio_device = select_microphone()
    model = load_whisper()
    esp32 = connect_esp32()

    print()
    print("============================================")
    print("           VOICE CONTROL READY")
    print("============================================")
    print()
    print("Commands:")
    print("  Forward | Backward | Left | Right | Stop")
    print("  Sit | Stand / Up | Stretch / Down | Dance | Shake | Hi")
    print("  Temperature | Humidity | Gas | Status")
    print("  Exit / Quit (or CTRL+C)")
    print()
    print("============================================")

    try:
        while True:
            raw_audio = record_audio(audio_device)
            if raw_audio is None:
                time.sleep(1)
                continue

            audio = preprocess_audio(raw_audio)
            if audio is None:
                print("[SILENCE]")
                continue

            text = speech_to_text(model, audio)
            if not text:
                print("[NO SPEECH]")
                continue

            print()
            print("[YOU SAID]", text)

            command = convert_voice_to_command(text)
            if command is None:
                print("[IGNORED] No valid robot command.")
                continue

            if command == "EXIT":
                print("Stopping robot and exiting...")
                send_command(esp32, "STOP")
                break

            success = send_command(esp32, command)
            if not success:
                print()
                print("[WARNING] Command was NOT delivered to ESP32.")
                print("[WARNING] Check Bluetooth COM port.")
                print()

    except KeyboardInterrupt:
        print()
        print("Stopping robot...")
        try:
            send_command(esp32, "STOP")
        except Exception:
            pass

    finally:
        time.sleep(0.3)
        try:
            esp32.close()
        except Exception:
            pass

        print()
        print("ESP32 Bluetooth closed.")
        print("ROOT Safe Voice Controller stopped.")


if __name__ == "__main__":
    main()
