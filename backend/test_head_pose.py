from video.video_input import VideoInput
from detection.face_detection import FaceDetector
from features.head_pose import HeadPoseEstimator
import cv2

video = VideoInput(0)
detector = FaceDetector()
pose_estimator = HeadPoseEstimator()

while True:
    ret, frame = video.get_frame()
    if not ret:
        break

    faces = detector.detect_faces(frame)

    for face in faces:
        landmarks = face["landmarks"]
        yaw, pitch = pose_estimator.estimate_pose(landmarks)

        x1, y1, x2, y2 = face["bbox"]
        cv2.putText(
            frame,
            f"Yaw: {yaw:.1f} Pitch: {pitch:.1f}",
            (x1, y2 + 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )

    cv2.imshow("Module B4 - Head Pose Estimation", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
