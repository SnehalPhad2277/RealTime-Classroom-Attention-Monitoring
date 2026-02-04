from video.video_input import VideoInput
import cv2

video = VideoInput(0)  # Change to video path if needed

while True:
    ret, frame = video.get_frame()
    if not ret:
        break

    cv2.imshow("Module B1 Test - Video Input", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
