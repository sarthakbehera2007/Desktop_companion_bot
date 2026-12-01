import sounddevice as sd
import numpy as np
import requests
from faster_whisper import WhisperModel

# -------------------------
# ROOT configuration
# -------------------------

MIC_DEVICE = 2
SAMPLE_RATE = 16000
RECORD_SECONDS = 7

QWEN_URL = "http://127.0.0.1:8080/v1/chat/completions"

STT_MODEL = "small"
STT_MODEL_DIR = r"E:\ROOT\stt\models"

# -------------------------
# Load Whisper
# -------------------------

print("Loading Whisper...")
whisper = WhisperModel(
    STT_MODEL,
    device="cpu",
    compute_type="int8",
    download_root=STT_MODEL_DIR
)

print("ROOT voice system ready.")

# -------------------------
# Qwen
# -------------------------

def ask_root(text):

    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are ROOT, a local AI companion robot. "
                    "Answer clearly and concisely."
                )
            },
            {
                "role": "user",
                "content": text
            }
        ],
        "temperature": 0.7,
        "max_tokens": 256
    }

    response = requests.post(
        QWEN_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"]

# -------------------------
# Voice loop
# -------------------------

while True:

    print("\nListening...")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE
    )

    sd.wait()

    audio = audio.flatten()

    print("Transcribing...")

    segments, info = whisper.transcribe(
        audio,
        language="en",
        beam_size=5
    )

    text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    if not text:
        print("No speech detected.")
        continue

    print("\nYou:", text)

    try:

        answer = ask_root(text)

        print("\nROOT:", answer)

    except Exception as e:

        print("\nQwen error:", e)
