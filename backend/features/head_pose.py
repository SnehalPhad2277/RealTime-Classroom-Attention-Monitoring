class HeadPoseEstimator:
    """
    Head Pose Estimation Module (Yaw & Pitch)
    """

    def estimate_pose(self, landmarks):
        """
        Estimate yaw and pitch using facial landmarks
        Returns: (yaw, pitch)
        """

        # Key landmarks (MediaPipe indices)
        nose = landmarks[1]
        left_cheek = landmarks[234]
        right_cheek = landmarks[454]
        chin = landmarks[152]
        forehead = landmarks[10]

        # Horizontal head movement (Yaw)
        yaw = (right_cheek.x - left_cheek.x) * 100

        # Vertical head movement (Pitch)
        pitch = (chin.y - forehead.y) * 100

        return yaw, pitch
