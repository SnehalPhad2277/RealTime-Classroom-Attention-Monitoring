import numpy as np

# MediaPipe eye landmark indexes
LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]

class EyeTracker:
    """
    Eye Tracking & EAR Calculation Module
    """

    @staticmethod
    def compute_ear(eye_points):
        """
        Compute Eye Aspect Ratio (EAR)
        """
        vertical_1 = np.linalg.norm(eye_points[1] - eye_points[5])
        vertical_2 = np.linalg.norm(eye_points[2] - eye_points[4])
        horizontal = np.linalg.norm(eye_points[0] - eye_points[3])

        if horizontal == 0:
            return 0.0

        ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return ear

    def extract_eye_landmarks(self, landmarks, image_width, image_height):
        """
        Extract left & right eye landmarks
        """
        left_eye = np.array([
            [landmarks[i].x * image_width, landmarks[i].y * image_height]
            for i in LEFT_EYE_IDX
        ])

        right_eye = np.array([
            [landmarks[i].x * image_width, landmarks[i].y * image_height]
            for i in RIGHT_EYE_IDX
        ])

        return left_eye, right_eye
