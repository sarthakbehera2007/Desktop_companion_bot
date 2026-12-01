from pathlib import Path

import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ==========================================
# ROOT VISION SYSTEM
# FACE DETECTION
# ==========================================

MODEL_PATH = str(
    Path(__file__).resolve().parent
    / "models"
    / "face_detector.tflite"
)


print()
print("========================================")
print("          ROOT VISION SYSTEM")
print("========================================")
print()
print("Loading MediaPipe Face Detector...")
print()


# ==========================================
# MODEL
# ==========================================

base_options = python.BaseOptions(
    model_asset_path=MODEL_PATH
)


options = vision.FaceDetectorOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.IMAGE,
    min_detection_confidence=0.6
)


detector = vision.FaceDetector.create_from_options(
    options
)


# ==========================================
# CAMERA
# ==========================================

camera = cv2.VideoCapture(0)


if not camera.isOpened():

    print("ERROR: Could not open camera.")

    detector.close()

    raise SystemExit


print("Camera started.")
print("Press Q to quit.")
print()


# ==========================================
# MAIN LOOP
# ==========================================

while True:

    success, frame = camera.read()

    if not success:

        print(
            "ERROR: Could not read camera frame."
        )

        break


    # --------------------------------------
    # OpenCV BGR → RGB
    # --------------------------------------

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )


    # --------------------------------------
    # MediaPipe Image
    # --------------------------------------

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb_frame
    )


    # --------------------------------------
    # Face detection
    # --------------------------------------

    result = detector.detect(
        mp_image
    )


    face_count = len(
        result.detections
    )


    # ======================================
    # DRAW DETECTIONS
    # ======================================

    for detection in result.detections:

        bbox = detection.bounding_box

        x = bbox.origin_x
        y = bbox.origin_y

        width = bbox.width
        height = bbox.height


        # Keep coordinates inside frame
        x = max(
            0,
            x
        )

        y = max(
            0,
            y
        )


        x2 = min(
            frame.shape[1],
            x + width
        )

        y2 = min(
            frame.shape[0],
            y + height
        )


        cv2.rectangle(
            frame,
            (x, y),
            (x2, y2),
            (255, 255, 255),
            2
        )


        # Detection score
        if detection.categories:

            score = detection.categories[0].score

            label = f"FACE {score:.2f}"

        else:

            label = "FACE"


        cv2.putText(
            frame,
            label,
            (x, max(25, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )


    # ======================================
    # ROOT STATUS
    # ======================================

    if face_count > 0:

        status = "FACE DETECTED"

    else:

        status = "NO FACE"


    # ======================================
    # DISPLAY
    # ======================================

    cv2.putText(
        frame,
        "ROOT VISION",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )


    cv2.putText(
        frame,
        status,
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )


    cv2.putText(
        frame,
        f"Faces: {face_count}",
        (20, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )


    cv2.imshow(
        "ROOT Vision",
        frame
    )


    # ======================================
    # EXIT
    # ======================================

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):

        break


# ==========================================
# CLEANUP
# ==========================================

camera.release()

cv2.destroyAllWindows()

detector.close()


print()
print("ROOT Vision stopped.")