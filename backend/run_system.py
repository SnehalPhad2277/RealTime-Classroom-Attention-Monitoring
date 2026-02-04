import cv2
from detection.yolo_face_detection import YOLOFaceDetector
from detection.face_landmarks import FaceLandmarkDetector
from features.eye_tracking import EyeTracker
from features.head_pose import HeadPoseEstimator
from attention.industry_classifier import IndustryAttentionEstimator
from video.video_input import VideoInput

# -------------------------------------------------
# Initializations
# -------------------------------------------------
yolo_detector = YOLOFaceDetector("models/yolov8n-face.pt")
landmark_detector = FaceLandmarkDetector()

eye_tracker = EyeTracker()
pose_estimator = HeadPoseEstimator()

estimators = {}
video_source = None
current_source = None

# -------------------------------------------------
def _release_source():
    global video_source
    if video_source:
        video_source.release()
        video_source = None

# -------------------------------------------------
def set_video_source(video_path=None):
    global video_source, estimators, current_source
    estimators = {}
    _release_source()

    if video_path:
        video_source = VideoInput(video_path)
        current_source = "file"
    else:
        video_source = VideoInput(0)
        current_source = "webcam"

# start webcam by default
set_video_source(None)

# -------------------------------------------------
def process_frame(update_callback):
    if not video_source:
        return None

    ret, frame = video_source.get_frame()
    if not ret:
        if current_source == "file":
            _release_source()
        return None

    faces = yolo_detector.detect(frame)

    for idx, face in enumerate(faces):
        x1, y1, x2, y2 = face["bbox"]
        face_crop = frame[y1:y2, x1:x2]

        if face_crop.size == 0:
            continue

        landmarks = landmark_detector.get_landmarks(face_crop)
        if landmarks is None:
            continue

        h, w, _ = face_crop.shape

        left_eye, right_eye = eye_tracker.extract_eye_landmarks(
            landmarks, w, h
        )

        ear = (
            eye_tracker.compute_ear(left_eye) +
            eye_tracker.compute_ear(right_eye)
        ) / 2

        yaw, _ = pose_estimator.estimate_pose(landmarks)

        if idx not in estimators:
            estimators[idx] = IndustryAttentionEstimator()

        state, score = estimators[idx].update(ear, yaw)
        update_callback(idx, state, score)

        # Visualization
        color = (
            (0, 255, 0) if state == "Attentive"
            else (0, 255, 255) if state == "Partially Attentive"
            else (0, 0, 255)
        )

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, f"ID:{idx}", (x1, y1 - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f"{state}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return frame
