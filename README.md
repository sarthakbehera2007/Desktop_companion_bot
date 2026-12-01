# Desktop Companion Bot

Desktop Companion Bot is a local-first companion robot project. A Windows PC
handles speech recognition and optional local AI chat, while ESP32 firmware
controls the robot, sensors, and animated face display. An optional
ESP32-S3-EYE project runs face detection on the camera board itself.

## Features

- Voice commands using Faster-Whisper and a microphone
- Bluetooth Serial control for the quadruped robot
- TFT expressions, four servo-driven legs, touch input, and environmental
  sensors
- Optional OpenCV/MediaPipe face detection using a PC camera
- Optional on-device face detection on the ESP32-S3-EYE using Espressif ESP-WHO
- Optional chat through a local Qwen-compatible HTTP server
- 
<img width="718" height="782" alt="WhatsApp Image 2026-12-02 at 12 43 53 AM" src="https://github.com/user-attachments/assets/96e5c54c-071c-4afa-86a7-4ab85460bb31" />


## Project layout

| Path | Description |
|---|---|
| [`esp32/root_robot/root_robot.ino`](esp32/root_robot/root_robot.ino) | Arduino firmware for the quadruped robot controller |
| [`esp32/esp32_s3_eye_face_detection/`](esp32/esp32_s3_eye_face_detection/) | ESP-IDF flashing workflow for on-device detection on ESP32-S3-EYE |
| [`buds.py`](buds.py) | Main voice controller with microphone and Bluetooth port discovery |
| [`root_bluetooth.py`](root_bluetooth.py) | Voice controller for a manually configured serial port |
| [`root_voice.py`](root_voice.py) | Interactive microphone and serial-port selection |
| [`root_voice_controller.py`](root_voice_controller.py) | Voice control with optional local Qwen command parsing |
| [`root_vision.py`](root_vision.py) | Face detection from the computer's camera |
| [`root_agent.py`](root_agent.py) | Text chat client for a local Qwen-compatible server |
| [`models/`](models/) | Local vision model assets and model tests |
| [`cyber/`](cyber/) | Optional process and AI analysis utilities |

## Requirements

- Windows 10/11
- Python 3.10 or later
- An ESP32 board with Bluetooth Classic SPP for the robot firmware (the
  ESP32-S3-EYE is a separate camera board and is not a replacement for this
  controller)
- A Bluetooth microphone or computer microphone

<img width="774" height="744" alt="WhatsApp Image 2026-12-02 at 12 43 52 AM" src="https://github.com/user-attachments/assets/0c944707-606c-4a46-9c93-3ab989c92a7f" />

### Set up Python

From the project directory, create and activate a virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install faster-whisper sounddevice numpy pyserial requests opencv-python mediapipe psutil
```

The packages are shared by optional scripts; you do not need to run every
script. Faster-Whisper downloads its selected speech model the first time it
runs.

## Run voice control

1. Upload [`root_robot.ino`](esp32/root_robot/root_robot.ino) to the robot
   controller using Arduino IDE.
2. Pair the PC with the ESP32 Bluetooth device named `ESP32-CONTROLLER`.
3. Start the microphone-based controller:

   ```powershell
   python buds.py
   ```

`buds.py` attempts to find a supported headset microphone and the Bluetooth
serial port. If no matching microphone is found, select one from the displayed
audio-device list. If automatic Bluetooth discovery does not find the device,
use [`root_bluetooth.py`](root_bluetooth.py) and update its `SERIAL_PORT` and
`MIC_DEVICE` settings for your computer.

Other useful options:

```powershell
python root_voice.py
python root_voice_controller.py
```

The voice controller supports movement, poses, sensor queries, and stop
commands. The exact spoken phrases and aliases are defined in the Python
controller and ESP32 firmware.

## Voice and robot hardware

The pin assignments below are defined in
[`root_robot.ino`](esp32/root_robot/root_robot.ino).

| Component | ESP32 pin(s) |
|---|---|
| ST7735 TFT | CS 5, DC 2, RST 4, MOSI 23, SCLK 18 |
| Front-left / front-right servos | 27 / 33 |
| Rear-left / rear-right servos | 25 / 26 |
| DHT11 temperature/humidity sensor | 19 |
| TTP223 touch sensor | 21 |
| MQ-2 gas sensor | 34 |
| HC-SR04 ultrasonic sensor | TRIG 13, ECHO 14 |

Install these Arduino libraries before compiling the sketch:

- Adafruit GFX Library
- Adafruit ST7735 and ST7789 Library
- DHT sensor library
- ESP32Servo

Select the correct ESP32 board and serial port in Arduino IDE. Use a suitable
external supply for the servos; do not power multiple servos from the board's
3.3 V output. Disconnect power before changing wiring.

## Face detection

### On the ESP32-S3-EYE

The S3-EYE setup is independent from the robot controller firmware. Follow
[`esp32/esp32_s3_eye_face_detection/README.md`](esp32/esp32_s3_eye_face_detection/README.md)
to build and flash Espressif's ESP-WHO example. The example uses the S3-EYE
camera and display and performs detection locally on the board. It also
supports face enrollment/recognition; it does not add camera support to
`root_robot.ino`.

### On the computer

Connect a camera to the PC and run:

```powershell
python root_vision.py
```

This opens camera index `0`, draws face boxes, and displays a live face count.
Press **Q** in the camera window to exit. The MediaPipe face detector model is
[`models/face_detector.tflite`](models/face_detector.tflite).

## Optional local AI chat

`root_agent.py` and the Qwen-enabled voice scripts expect an OpenAI-compatible
chat-completions endpoint at `http://127.0.0.1:8080/v1/chat/completions`.
Start your local Qwen server separately before using those scripts. This
endpoint is local to the PC; no cloud service is required by these clients.

## Diagnostics

```powershell
python mic_test.py
python voice_test.py
python buds_test.py
python buds_fast_test.py
```

These scripts help diagnose microphone, transcription, and Bluetooth serial
setup. Some diagnostic scripts contain machine-specific device indices; adjust
them for your PC.
