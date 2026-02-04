import os
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class FaceDetector:
    def __init__(self, max_faces=5):
        # Absolute path to model
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        MODEL_PATH = os.path.join(BASE_DIR, "models", "face_landmarker.task")

        # ---- Base options (CPU only) ----
        base_options = python.BaseOptions(
            model_asset_path=MODEL_PATH,
            delegate=python.BaseOptions.Delegate.CPU
        )

        # ---- Vision options (explicit IMAGE mode) ----
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_faces=max_faces,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False
        )

        self.detector = vision.FaceLandmarker.create_from_options(options)

    def detect_faces(self, frame):
        h, w, _ = frame.shape

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        result = self.detector.detect(mp_image)

        faces = []
        if result.face_landmarks:
            for landmarks in result.face_landmarks:
                xs = [lm.x * w for lm in landmarks]
                ys = [lm.y * h for lm in landmarks]

                faces.append({
                    "landmarks": landmarks,
                    "bbox": (
                        int(min(xs)), int(min(ys)),
                        int(max(xs)), int(max(ys))
                    )
                })

        return faces
