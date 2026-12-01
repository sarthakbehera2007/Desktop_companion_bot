import serial
import serial.tools.list_ports
import sounddevice as sd
import numpy as np
import time

from faster_whisper import WhisperModel


# ============================================================
# CONFIGURATION
# ============================================================

BAUD_RATE = 115200

# Faster-Whisper model
# "tiny" = fastest
# "base" = better accuracy
# "small" = better but slower
MODEL_SIZE = "base"

SAMPLE_RATE = 16000
RECORD_SECONDS = 3


# ============================================================
# LOAD WHISPER
# ============================================================

print()
print("========================================")
print("        ROOT VOICE CONTROLLER")
print("========================================")
print()

print("Loading Faster-Whisper...")

model = WhisperModel(
    MODEL_SIZE,
    device="cpu",
    compute_type="int8"
)

print("Whisper loaded.")
print()


# ============================================================
# LIST AUDIO DEVICES
# ============================================================

def show_audio_devices():

    print("Available audio devices:")
    print("----------------------------------------")

    devices = sd.query_devices()

    for i, device in enumerate(devices):

        if device["max_input_channels"] > 0:

            print(
                f"{i}: "
                f"{device['name']} "
                f"(inputs={device['max_input_channels']})"
            )

    print()


# ============================================================
# SELECT MICROPHONE
# ============================================================

def select_microphone():

    show_audio_devices()

    choice = input(
        "Enter microphone device number "
        "(press Enter for default): "
    ).strip()

    if choice == "":
        return None

    try:
        return int(choice)

    except ValueError:
        print("Invalid device number.")
        return None


# ============================================================
# LIST BLUETOOTH COM PORTS
# ============================================================

def show_com_ports():

    ports = list(serial.tools.list_ports.comports())

    print()
    print("Available COM ports:")
    print("----------------------------------------")

    if not ports:
        print("No COM ports found.")
        return []

    for i, port in enumerate(ports):

        print(
            f"{i}: "
            f"{port.device} - "
            f"{port.description}"
        )

    print()

    return ports


# ============================================================
# CONNECT TO ROOT BLUETOOTH
# ============================================================

def connect_root():

    ports = show_com_ports()

    if not ports:
        return None

    while True:

        choice = input(
            "Select ROOT Bluetooth COM port number: "
        ).strip()

        try:
            index = int(choice)

            if 0 <= index < len(ports):

                selected_port = ports[index].device
                break

        except ValueError:
            pass

        print("Invalid selection.")

    print()
    print("Connecting to:", selected_port)

    try:

        root = serial.Serial(
            selected_port,
            BAUD_RATE,
            timeout=1
        )

        time.sleep(2)

        print("ROOT Bluetooth connected.")
        print()

        return root

    except Exception as e:

        print()
        print("Connection failed:")
        print(e)
        print()

        return None


# ============================================================
# SEND COMMAND
# ============================================================

def send_command(root, command):

    command = command.strip().upper()

    if command == "":
        return

    root.write(
        (command + "\n").encode("ascii")
    )

    root.flush()

    print()
    print("ROOT COMMAND:", command)


# ============================================================
# VOICE -> ROBOT COMMAND
# ============================================================

def convert_voice_to_command(text):

    text = text.lower().strip()

    # Remove common punctuation
    text = text.replace(".", "")
    text = text.replace(",", "")
    text = text.replace("!", "")
    text = text.replace("?", "")

    print("Heard:", text)

    # --------------------------------------------------------
    # STOP
    # --------------------------------------------------------

    if (
        "stop" in text
        or "halt" in text
        or "freeze" in text
        or "don't move" in text
        or "do not move" in text
    ):
        return "S"

    # --------------------------------------------------------
    # FORWARD
    # --------------------------------------------------------

    if (
        "move forward" in text
        or "go forward" in text
        or "walk forward" in text
        or "forward" in text
        or "come forward" in text
    ):
        return "F"

    # --------------------------------------------------------
    # BACKWARD
    # --------------------------------------------------------

    if (
        "move backward" in text
        or "go backward" in text
        or "walk backward" in text
        or "backward" in text
        or "move back" in text
        or "go back" in text
    ):
        return "B"

    # --------------------------------------------------------
    # LEFT
    # --------------------------------------------------------

    if (
        "turn left" in text
        or "move left" in text
        or "go left" in text
        or "left" in text
    ):
        return "L"

    # --------------------------------------------------------
    # RIGHT
    # --------------------------------------------------------

    if (
        "turn right" in text
        or "move right" in text
        or "go right" in text
        or "right" in text
    ):
        return "R"

    # --------------------------------------------------------
    # SIT
    # --------------------------------------------------------

    if (
        "sit down" in text
        or "sit" in text
    ):
        return "SIT"

    # --------------------------------------------------------
    # STAND / UP
    # --------------------------------------------------------

    if (
        "stand up" in text
        or "stand" in text
        or "get up" in text
        or "wake up" in text
    ):
        return "UP"

    # --------------------------------------------------------
    # STRETCH
    # --------------------------------------------------------

    if "stretch" in text:
        return "STRETCH"

    # --------------------------------------------------------
    # HI
    # --------------------------------------------------------

    if (
        "say hi" in text
        or "say hello" in text
        or "hello" in text
        or "hi" in text
        or "wave" in text
    ):
        return "HI"

    # --------------------------------------------------------
    # DANCE
    # --------------------------------------------------------

    if (
        "dance" in text
        or "do a dance" in text
    ):
        return "DANCE"

    # --------------------------------------------------------
    # SHAKE
    # --------------------------------------------------------

    if (
        "shake" in text
        or "shake yourself" in text
    ):
        return "SHAKE"

    # --------------------------------------------------------
    # EXPRESSIONS
    # --------------------------------------------------------

    if "happy" in text:
        return "HAPPY"

    if "sad" in text:
        return "SAD"

    if "angry" in text:
        return "ANGRY"

    if "sleep" in text:
        return "SLEEP"

    # --------------------------------------------------------
    # NOTHING MATCHED
    # --------------------------------------------------------

    return None


# ============================================================
# RECORD AUDIO
# ============================================================

def record_voice(mic_device):

    print()
    print("Listening...")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=mic_device
    )

    sd.wait()

    print("Recording complete.")

    return audio.flatten()


# ============================================================
# SPEECH TO TEXT
# ============================================================

def speech_to_text(audio):

    segments, info = model.transcribe(
        audio,
        language="en",
        beam_size=5,
        vad_filter=True
    )

    text = ""

    for segment in segments:

        text += segment.text

    return text.strip()


# ============================================================
# MAIN
# ============================================================

def main():

    print()
    print("ROOT VOICE CONTROL")
    print()

    # --------------------------------------------------------
    # MICROPHONE
    # --------------------------------------------------------

    mic_device = select_microphone()

    print()

    # --------------------------------------------------------
    # BLUETOOTH
    # --------------------------------------------------------

    root = connect_root()

    if root is None:

        print("Could not connect to ROOT.")
        return

    # --------------------------------------------------------
    # COMMAND LIST
    # --------------------------------------------------------

    print("========================================")
    print("VOICE COMMANDS")
    print("========================================")
    print()
    print("Move forward")
    print("Move backward")
    print("Turn left")
    print("Turn right")
    print("Stop")
    print("Sit")
    print("Stand up")
    print("Stretch")
    print("Say hi")
    print("Dance")
    print("Shake")
    print("Happy")
    print("Sad")
    print("Angry")
    print("Sleep")
    print()
    print("Say 'exit program' to quit.")
    print()
    print("========================================")
    print()

    try:

        while True:

            # ------------------------------------------------
            # RECORD
            # ------------------------------------------------

            audio = record_voice(mic_device)

            # ------------------------------------------------
            # SPEECH TO TEXT
            # ------------------------------------------------

            text = speech_to_text(audio)

            if not text:

                print("Nothing detected.")
                continue

            print("Recognized:", text)

            # ------------------------------------------------
            # EXIT
            # ------------------------------------------------

            if (
                "exit program" in text.lower()
                or "quit program" in text.lower()
            ):

                send_command(root, "S")
                break

            # ------------------------------------------------
            # COMMAND
            # ------------------------------------------------

            command = convert_voice_to_command(text)

            if command is None:

                print("No valid ROOT command detected.")
                continue

            # ------------------------------------------------
            # SEND
            # ------------------------------------------------

            send_command(root, command)

    except KeyboardInterrupt:

        print()
        print("Keyboard interrupt.")

    finally:

        # ALWAYS STOP ROOT
        try:
            send_command(root, "S")
            time.sleep(0.3)
        except Exception:
            pass

        try:
            root.close()
        except Exception:
            pass

        print()
        print("ROOT stopped.")
        print("Bluetooth disconnected.")


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    main()