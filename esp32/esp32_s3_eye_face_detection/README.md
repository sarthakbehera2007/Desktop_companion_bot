# ESP32-S3-EYE on-device face detection

This uses Espressif's ESP-WHO `human_face_recognition` example, which runs the
camera and face-detection pipeline on the ESP32-S3-EYE. It is a separate
ESP-IDF project; the existing `root_robot.ino` targets a different ESP32
controller and is not changed.

## Requirements

- ESP32-S3-EYE board
- ESP-IDF 5.5 (the upstream example also lists 5.4 and 6.x as supported)
- Git and an ESP-IDF PowerShell environment, where `idf.py` is on `PATH`

Clone [Espressif ESP-WHO](https://github.com/espressif/esp-who) if you do not
already have it:

```powershell
git clone https://github.com/espressif/esp-who.git "$HOME\esp-who"
```

Connect the ESP32-S3-EYE over USB, then run this from an ESP-IDF PowerShell
terminal at the root of this repository:

```powershell
.\esp32\esp32_s3_eye_face_detection\flash.ps1 `
  -EspWhoPath "$HOME\esp-who" `
  -Port COM3
```

Replace `COM3` with the board's serial port. Omit `-Port` to let ESP-IDF choose
the port. The script selects the upstream S3-EYE board configuration, builds
the example, flashes it, and opens the serial monitor.

The upstream example uses the board's camera and LCD. Its physical buttons
support recognition, enrollment, and deleting the last enrolled face; face
detection runs locally on the S3-EYE rather than on the computer.
