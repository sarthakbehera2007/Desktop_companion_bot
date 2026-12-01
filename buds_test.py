import sounddevice as sd
import serial
import time
from faster_whisper import WhisperModel

# ============================================================
# ROOT ROBOT - AIRDOPES 111v2 VOICE CONTROL
# ============================================================

# ------------------------------------------------------------
# Airdopes 111v2 microphone device number
# ------------------------------------------------------------
# First run:
#
# python -c "import sounddevice as sd; print(sd.query_devices())"
#
# Find:
# Airdopes 111v2
# Airdopes 111v2 Hands-Free
# or similar
#
# Then put that number here.
# ------------------------------------------------------------

AUDIO_DEVICE = 2


# ------------------------------------------------------------
# ESP32 Bluetooth outgoing COM port
# ------------------------------------------------------------

BLUETOOTH_COM = "COM6"

BAUD_RATE = 115200


# ------------------------------------------------------------
# AUDIO
# ------------------------------------------------------------

SAMPLE_RATE = 16000

RECORD_SECONDS = 3


# ------------------------------------------------------------
# WHISPER
# ------------------------------------------------------------

MODEL_SIZE = "base"


# ============================================================
# SHOW AUDIO DEVICES
# ============================================================

print()
print("==============================================")
print("        ROOT ROBOT VOICE CONTROLLER")
print("==============================================")
print()

print("Available audio devices:")
print()

try:
    print(sd.query_devices())
except Exception as e:
    print("Could not list audio devices:")
    print(e)

print()
print("----------------------------------------------")
print("Selected Airdopes microphone:", AUDIO_DEVICE)
print("----------------------------------------------")
print()


# ============================================================
# LOAD WHISPER
# ============================================================

print("Loading Faster-Whisper...")

try:

    model = WhisperModel(
        MODEL_SIZE,
        device="cpu",
        compute_type="int8"
    )

except Exception as e:

    print()
    print("ERROR loading Whisper:")
    print(e)
    raise SystemExit


print("Whisper ready.")
print()


# ============================================================
# CONNECT ESP32 BLUETOOTH
# ============================================================

print("Connecting to ESP32...")
print("Bluetooth COM:", BLUETOOTH_COM)

try:

    esp32 = serial.Serial(
        port=BLUETOOTH_COM,
        baudrate=BAUD_RATE,
        timeout=2,
        write_timeout=5
    )

    time.sleep(2)

    print("ESP32 Bluetooth connected.")

except Exception as e:

    print()
    print("==============================================")
    print("BLUETOOTH CONNECTION ERROR")
    print("==============================================")
    print(e)
    print()
    print("Change:")
    print('BLUETOOTH_COM = "COM6"')
    print()
    print("to your ESP32 outgoing Bluetooth COM port.")
    print()

    raise SystemExit


# ============================================================
# COMMAND CONVERSION
# ============================================================

def convert_voice_to_command(text):

    text = text.lower().strip()

    # ========================================================
    # MOVEMENT
    # ========================================================

    if "go forward" in text:
        return "FORWARD"

    if "move forward" in text:
        return "FORWARD"

    if "forward" in text:
        return "FORWARD"


    if "go backward" in text:
        return "BACKWARD"

    if "move backward" in text:
        return "BACKWARD"

    if "backward" in text:
        return "BACKWARD"


    if "turn left" in text:
        return "LEFT"

    if text == "left":
        return "LEFT"


    if "turn right" in text:
        return "RIGHT"

    if text == "right":
        return "RIGHT"


    # ========================================================
    # STOP
    # ========================================================

    if "stop robot" in text:
        return "STOP"

    if "stop" in text:
        return "STOP"


    # ========================================================
    # ROBOT ACTIONS
    # ========================================================

    if "sit down" in text:
        return "SIT"

    if text == "sit":
        return "SIT"


    if "stand up" in text:
        return "UP"

    if text == "stand":
        return "UP"

    if text == "up" or text == "get up":
        return "UP"


    if "stretch" in text:
        return "STRETCH"


    if "dance" in text:
        return "DANCE"


    if "shake" in text:
        return "SHAKE"


    # ========================================================
    # TEMPERATURE
    # ========================================================

    if "what is the temperature" in text:
        return "TEMP"

    if "temperature" in text:
        return "TEMP"

    if "temp" in text:
        return "TEMP"


    # ========================================================
    # HUMIDITY
    # ========================================================

    if "what is the humidity" in text:
        return "HUMIDITY"

    if "humidity" in text:
        return "HUMIDITY"

    if "moisture" in text:
        return "MOISTURE"


    # ========================================================
    # GAS / SMOKE
    # ========================================================

    if "gas level" in text:
        return "GAS"

    if "gas" in text:
        return "GAS"

    if "smoke" in text:
        return "GAS"


    # ========================================================
    # SENSOR STATUS
    # ========================================================

    if "sensor status" in text:
        return "STATUS"

    if "show sensors" in text:
        return "STATUS"

    if "show sensor" in text:
        return "STATUS"

    if "status" in text:
        return "STATUS"


    # ========================================================
    # NOTHING RECOGNIZED
    # ========================================================

    return None


# ============================================================
# RECORD FROM AIRDOPES 111v2
# ============================================================

def record_from_buds():

    print()
    print("----------------------------------------------")
    print("Listening through Airdopes 111v2...")
    print("----------------------------------------------")

    try:

        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            device=AUDIO_DEVICE
        )

        sd.wait()

        return audio.flatten()

    except Exception as e:

        print()
        print("MICROPHONE ERROR")
        print("----------------------------------------------")
        print(e)
        print()
        print("Check AUDIO_DEVICE.")
        print("Run:")
        print()
        print(
            'python -c "import sounddevice as sd; print(sd.query_devices())"'
        )
        print()

        return None


# ============================================================
# SPEECH TO TEXT
# ============================================================

def speech_to_text(audio):

    if audio is None:
        return ""

    try:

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

    except Exception as e:

        print("Whisper error:")
        print(e)

        return ""


# ============================================================
# SEND COMMAND TO ESP32
# ============================================================

def send_command(command):

    try:

        packet = command + "\n"

        esp32.write(packet.encode("utf-8"))

        esp32.flush()

        print()
        print("==============================================")
        print("ESP32 COMMAND:", command)
        print("==============================================")
        print()

        return True

    except Exception as e:

        print()
        print("BLUETOOTH SEND ERROR")
        print("----------------------------------------------")
        print(e)
        print()

        return False


# ============================================================
# MAIN LOOP
# ============================================================

print()
print("==============================================")
print("          VOICE CONTROL READY")
print("==============================================")
print()
print("Use your Airdopes 111v2 and say:")
print()
print("  Forward")
print("  Backward")
print("  Left")
print("  Right")
print("  Stop")
print("  Sit")
print("  Stand")
print("  Stretch")
print("  Dance")
print("  Shake")
print()
print("  Temperature")
print("  Humidity")
print("  Gas")
print("  Sensor status")
print()
print("----------------------------------------------")
print("CTRL + C = EXIT")
print("----------------------------------------------")
print()


try:

    while True:

        # ----------------------------------------------------
        # RECORD
        # ----------------------------------------------------

        audio = record_from_buds()

        if audio is None:
            time.sleep(1)
            continue


        # ----------------------------------------------------
        # SPEECH RECOGNITION
        # ----------------------------------------------------

        text = speech_to_text(audio)


        # ----------------------------------------------------
        # NOTHING HEARD
        # ----------------------------------------------------

        if not text:

            print("[NO SPEECH]")

            continue


        # ----------------------------------------------------
        # SHOW WHAT USER SAID
        # ----------------------------------------------------

        print()
        print("[YOU SAID]", text)


        # ----------------------------------------------------
        # CONVERT TO ROBOT COMMAND
        # ----------------------------------------------------

        command = convert_voice_to_command(text)


        # ----------------------------------------------------
        # UNKNOWN
        # ----------------------------------------------------

        if command is None:

            print("[IGNORED]")
            print("No valid robot command detected.")

            continue


        # ----------------------------------------------------
        # SEND TO ESP32
        # ----------------------------------------------------

        send_command(command)


except KeyboardInterrupt:

    print()
    print("==============================================")
    print("Stopping ROOT robot...")
    print("==============================================")


    # --------------------------------------------------------
    # SAFETY STOP
    # --------------------------------------------------------

    try:

        send_command("STOP")

    except Exception:
        pass


    time.sleep(1)


    # --------------------------------------------------------
    # CLOSE BLUETOOTH
    # --------------------------------------------------------

    try:

        esp32.close()

    except Exception:
        pass


    print("Bluetooth closed.")
    print("Voice controller stopped.")