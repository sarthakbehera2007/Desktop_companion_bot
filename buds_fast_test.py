import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel

# ============================================================
# ROOT — REFINED SPEECH RECOGNITION
# Airdopes 111v2 + Faster-Whisper SMALL
# ============================================================

MIC_DEVICE = 2
SAMPLE_RATE = 16000
CHANNELS = 1

MODEL_PATH = (
    r"E:\ROOT\stt\models\models--Systran--faster-whisper-small"
    r"\snapshots\536b0662742c02347bc0e980a01041f333bce120"
)

RECORD_SECONDS = 3.0


# ============================================================
# LOAD MODEL
# ============================================================

print()
print("==============================================")
print("        ROOT — REFINED VOICE ENGINE")
print("==============================================")
print()

print("Microphone : Airdopes 111v2")
print("Device     :", MIC_DEVICE)
print("Model      : Faster-Whisper SMALL")
print("Language   : English")
print()

print("Loading model...")

model = WhisperModel(
    MODEL_PATH,
    device="cpu",
    compute_type="int8",
    cpu_threads=8,
    num_workers=1
)

print("Whisper READY")
print()


# ============================================================
# AUDIO NORMALIZATION
# ============================================================

def normalize_audio(audio):

    audio = audio.astype(np.float32)

    # Remove DC offset
    audio = audio - np.mean(audio)

    # Peak normalization
    peak = np.max(np.abs(audio))

    if peak > 0.001:
        audio = audio / peak

    return audio


# ============================================================
# TRANSCRIBE
# ============================================================

def transcribe(audio):

    segments, info = model.transcribe(

        audio,

        language="en",

        task="transcribe",

        beam_size=1,

        best_of=5,

        temperature=0,

        condition_on_previous_text=False,

        compression_ratio_threshold=2.4,

        log_prob_threshold=-1.0,

        no_speech_threshold=0.6,

        vad_filter=True,

        vad_parameters={
            "threshold": 0.5,
            "min_silence_duration_ms": 350,
            "speech_pad_ms": 120,
            "min_speech_duration_ms": 200
        },

        initial_prompt=(
            "ROOT robot commands. "
            "Move forward. "
            "Move backward. "
            "Turn left. "
            "Turn right. "
            "Go forward. "
            "Go backward. "
            "Stop. "
            "Halt. "
            "Dance. "
            "Say hi. "
            "Be happy. "
            "Be sad. "
            "Be angry. "
            "Go to sleep."
        )
    )

    parts = []

    for segment in segments:

        text = segment.text.strip()

        if text:
            parts.append(text)

    return " ".join(parts).strip()


# ============================================================
# MAIN LOOP
# ============================================================

print("Try these commands:")
print()
print("  Move forward")
print("  Move backward")
print("  Turn left")
print("  Turn right")
print("  Stop")
print()
print("Speak clearly and pause after the command.")
print("CTRL+C to exit.")
print()


while True:

    try:

        input("Press ENTER → speak... ")

        print("Listening...")

        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            device=MIC_DEVICE
        )

        sd.wait()

        audio = audio.flatten()

        # ----------------------------------------
        # Audio level
        # ----------------------------------------

        rms = float(
            np.sqrt(
                np.mean(
                    np.square(audio)
                )
            )
        )

        peak = float(
            np.max(
                np.abs(audio)
            )
        )

        print(
            f"Audio RMS={rms:.5f} "
            f"Peak={peak:.5f}"
        )

        # ----------------------------------------
        # Reject silence
        # ----------------------------------------

        if rms < 0.002:

            print()
            print("NO SPEECH DETECTED")
            print()

            continue

        # ----------------------------------------
        # Normalize
        # ----------------------------------------

        audio = normalize_audio(audio)

        # ----------------------------------------
        # Whisper
        # ----------------------------------------

        print("Transcribing...")

        text = transcribe(audio)

        print()
        print("----------------------------------------")
        print("YOU SAID:")
        print(text if text else "[empty]")
        print("----------------------------------------")
        print()

    except KeyboardInterrupt:

        print()
        print("Voice engine stopped.")
        break

    except Exception as e:

        print()
        print("ERROR:")
        print(e)
        print()