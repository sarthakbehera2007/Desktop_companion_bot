import sounddevice as sd
import numpy as np

DEVICE = 1       # CHANGE if AirBass has another number
RATE = 16000
SECONDS = 4

print("Recording from AirBass...")
audio = sd.rec(
    int(RATE * SECONDS),
    samplerate=RATE,
    channels=1,
    dtype="float32",
    device=DEVICE
)

sd.wait()

rms = np.sqrt(np.mean(audio ** 2))

print("Recording complete.")
print("RMS:", rms)

if rms > 0.005:
    print("MIC WORKING")
else:
    print("MIC LEVEL VERY LOW")