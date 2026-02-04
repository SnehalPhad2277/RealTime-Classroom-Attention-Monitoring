import cv2
from collections import defaultdict

from detection.yolo_face_detection import YOLOFaceDetector
from detection.face_landmarks import FaceLandmarkDetector
from features.eye_tracking import EyeTracker
from features.head_pose import HeadPoseEstimator
from attention.industry_classifier import IndustryAttentionEstimator


def analyze_video_file(video_path):
    cap = cv2.VideoCapture(video_path)

    yolo_detector = YOLOFaceDetector("models/yolov8n-face.pt")
    landmark_detector = FaceLandmarkDetector()
    eye_tracker = EyeTracker()
    pose_estimator = HeadPoseEstimator()

    estimators = {}

    attention_log = defaultdict(lambda: {
        "Attentive": 0,
        "Partially Attentive": 0,
        "Not Attentive": 0,
        "total": 0
    })

    frame_count = 0
    SKIP_FRAMES = 3  # speed optimization

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        if frame_count % SKIP_FRAMES != 0:
            continue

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
                eye_tracker.compute_ear(left_eye)
                + eye_tracker.compute_ear(right_eye)
            ) / 2

            yaw, _ = pose_estimator.estimate_pose(landmarks)

            if idx not in estimators:
                estimators[idx] = IndustryAttentionEstimator()

            state, score = estimators[idx].update(ear, yaw)

            attention_log[idx][state] += 1
            attention_log[idx]["total"] += 1

    cap.release()

    report = {}
    for sid, data in attention_log.items():
        total = data["total"]
        if total == 0:
            continue

        report[sid] = {
            "Attentive (%)": round(data["Attentive"] / total * 100, 2),
            "Partially Attentive (%)": round(data["Partially Attentive"] / total * 100, 2),
            "Not Attentive (%)": round(data["Not Attentive"] / total * 100, 2)
        }

    return report
