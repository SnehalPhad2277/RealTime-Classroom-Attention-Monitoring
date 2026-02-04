from video.video_input import VideoInput
from detection.face_detection import FaceDetector
from features.eye_tracking import EyeTracker
from features.head_pose import HeadPoseEstimator
from attention.industry_classifier import IndustryAttentionEstimator
import cv2

video = VideoInput(0)
detector = FaceDetector()
eye_tracker = EyeTracker()
pose_estimator = HeadPoseEstimator()

estimators = {}

while True:
    ret, frame = video.get_frame()
    if not ret:
        break

    h, w, _ = frame.shape
    faces = detector.detect_faces(frame)

    for idx, face in enumerate(faces):
        if idx not in estimators:
            estimators[idx] = IndustryAttentionEstimator()

        estimator = estimators[idx]
        landmarks = face["landmarks"]

        left_eye, right_eye = eye_tracker.extract_eye_landmarks(
            landmarks, w, h
        )
        ear = (
            eye_tracker.compute_ear(left_eye)
            + eye_tracker.compute_ear(right_eye)
        ) / 2

        yaw, _ = pose_estimator.estimate_pose(landmarks)

        state, score = estimator.update(ear, yaw)

        color = (
            (0, 255, 0) if state == "Attentive"
            else (0, 255, 255) if state == "Partially Attentive"
            else (0, 0, 255)
        )

        x1, y1, x2, y2 = face["bbox"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(
            frame,
            f"{state} ({score:.2f})",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            color,
            2
        )

    cv2.imshow("Industry-Style Attention Estimation", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
