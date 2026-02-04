from video.video_input import VideoInput
from detection.face_detection import FaceDetector
import cv2

video = VideoInput(0)
detector = FaceDetector()

while True:
    ret, frame = video.get_frame()
    if not ret:
        break

    faces = detector.detect_faces(frame)

    for face in faces:
        x1, y1, x2, y2 = face["bbox"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    cv2.imshow("Module B2 - Face Detection (Tasks API)", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
