import cv2

class VideoInput:
    """
    Video Input Manager
    Handles webcam or prerecorded classroom video
    """

    def __init__(self, source=0):
        """
        source = 0 for webcam
        source = 'path/to/video.mp4' for prerecorded video
        """
        self.source = source
        self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise IOError("❌ Cannot open video source")

    def get_frame(self):
        """
        Reads a single frame from the video source
        Returns: (success, frame)
        """
        return self.cap.read()

    def release(self):
        """
        Release video resources
        """
        self.cap.release()
