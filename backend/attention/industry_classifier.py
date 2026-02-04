import time

class IndustryAttentionEstimator:
    """
    Industry-style Engagement Estimator
    Uses continuous scoring + hysteresis
    """

    def __init__(self):
        # Continuous engagement score (0–1)
        self.engagement = 1.0

        # EMA factor (industry typical: 0.1–0.3)
        self.alpha = 0.15

        # Thresholds
        self.EAR_CLOSED = 0.16
        self.YAW_SIDE = 18

        # State memory
        self.state = "Attentive"

    def update(self, ear, yaw):
        """
        Update engagement score based on signals
        """

        # -----------------------------
        # Convert signals → penalties
        # -----------------------------
        penalty = 0.0

        # Eye closed = strong penalty
        if ear < self.EAR_CLOSED:
            penalty += 0.6

        # Head turned = medium penalty
        if abs(yaw) > self.YAW_SIDE:
            penalty += 0.3

        # Normalize penalty
        penalty = min(penalty, 1.0)

        # -----------------------------
        # EMA update (industry standard)
        # -----------------------------
        target_engagement = 1.0 - penalty
        self.engagement = (
            self.alpha * target_engagement
            + (1 - self.alpha) * self.engagement
        )

        return self.map_state()

    def map_state(self):
        """
        Map engagement score → discrete state
        (with hysteresis)
        """

        # Enter Not Attentive
        if self.engagement < 0.3:
            self.state = "Not Attentive"

        # Enter Partially Attentive
        elif self.engagement < 0.65:
            self.state = "Partially Attentive"

        # Recover to Attentive
        elif self.engagement > 0.75:
            self.state = "Attentive"

        return self.state, self.engagement
