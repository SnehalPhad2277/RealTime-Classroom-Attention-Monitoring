from video.video_input import VideoInput
from detection.face_detection import FaceDetector
from features.eye_tracking import EyeTracker
import cv2

video = VideoInput(0)
detector = FaceDetector()
eye_tracker = EyeTracker()

while True:
    ret, frame = video.get_frame()
    if not ret:
        break

    h, w, _ = frame.shape
    faces = detector.detect_faces(frame)

    for face in faces:
        landmarks = face["landmarks"]

        left_eye, right_eye = eye_tracker.extract_eye_landmarks(
            landmarks, w, h
        )

        ear_left = eye_tracker.compute_ear(left_eye)
        ear_right = eye_tracker.compute_ear(right_eye)
        ear_avg = (ear_left + ear_right) / 2

        x1, y1, x2, y2 = face["bbox"]
        cv2.putText(
            frame,
            f"EAR: {ear_avg:.2f}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 0, 0),
            2
        )

    cv2.imshow("Module B3 - Eye Tracking", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
