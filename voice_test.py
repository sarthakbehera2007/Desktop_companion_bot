import sounddevice as sd
from faster_whisper import WhisperModel

# ============================================================
# ROOT VOICE TEST
# AirBass -> Microphone -> Faster-Whisper
# ============================================================

# AirBass microphone device
# Change this if your AirBass has a different device number.
DEVICE = 1

# Audio settings
SAMPLE_RATE = 16000
RECORD_SECONDS = 5

# Your existing local Faster-Whisper model
WHISPER_MODEL = (
    r"E:\ROOT\stt\models\models--Systran--faster-whisper-medium"
    r"\snapshots\08e178d48790749d25932bbc082711ddcfdfbc4f"
)


# ============================================================
# LOAD WHISPER
# ============================================================

print()
print("========================================")
print("        ROOT VOICE TEST")
print("========================================")
print()

print("[1/3] Loading local Faster-Whisper...")
print("Model:")
print(WHISPER_MODEL)
print()

model = WhisperModel(
    WHISPER_MODEL,
    device="cpu",
    compute_type="int8"
)

print("Whisper ready.")


# ============================================================
# SHOW MICROPHONE
# ============================================================

print()
print("[2/3] Checking microphone...")

try:
    device_info = sd.query_devices(DEVICE)

    print("Device:", device_info["name"])
    print("Input channels:", device_info["max_input_channels"])

    if device_info["max_input_channels"] < 1:
        print("ERROR: Selected device has no microphone input.")
        raise SystemExit

except Exception as e:
    print("Microphone error:", e)
    raise SystemExit


# ============================================================
# RECORD + TRANSCRIBE LOOP
# ============================================================

print()
print("[3/3] Voice system ready.")
print()
print("Speak for 5 seconds.")
print("Example:")
print("  Move forward")
print("  Move backward")
print("  Turn left")
print("  Turn right")
print("  Stop")
print("  Dance")
print("  Say hi")
print()
print("Press CTRL+C to exit.")
print()


try:

    while True:

        # ----------------------------------------------------
        # RECORD
        # ----------------------------------------------------

        print("----------------------------------------")
        print("Listening...")

        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            device=DEVICE
        )

        sd.wait()

        print("Recording complete.")

        # ----------------------------------------------------
        # CONVERT TO MONO 1D ARRAY
        # ----------------------------------------------------

        audio = audio.flatten()

        # ----------------------------------------------------
        # TRANSCRIBE
        # ----------------------------------------------------

        print("Transcribing...")

        segments, info = model.transcribe(
            audio,
            language="en",
            beam_size=5,
            vad_filter=True,
            vad_parameters={
                "min_silence_duration_ms": 500
            }
        )

        # ----------------------------------------------------
        # COLLECT TEXT
        # ----------------------------------------------------

        text_parts = []

        for segment in segments:
            text_parts.append(segment.text.strip())

        text = " ".join(text_parts).strip()

        # ----------------------------------------------------
        # OUTPUT
        # ----------------------------------------------------

        if text:

            print()
            print("YOU SAID:")
            print(text)
            print()

        else:

            print()
            print("No speech detected.")
            print()


except KeyboardInterrupt:

    print()
    print("Voice test stopped.")