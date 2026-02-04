class SessionManager:
    def __init__(self, session_type):
        self.session_type = session_type  # LIVE or RECORDED
        self.data = {}

    def update_student(self, student_id, state):
        if student_id not in self.data:
            self.data[student_id] = {
                "Attentive": 0,
                "Partially Attentive": 0,
                "Not Attentive": 0,
                "total": 0
            }

        self.data[student_id][state] += 1
        self.data[student_id]["total"] += 1

    def generate_report(self):
        report = {}
        for sid, stats in self.data.items():
            total = stats["total"]
            if total == 0:
                continue

            report[sid] = {
                "Attentive (%)": round(stats["Attentive"] / total * 100, 2),
                "Partially Attentive (%)": round(stats["Partially Attentive"] / total * 100, 2),
                "Not Attentive (%)": round(stats["Not Attentive"] / total * 100, 2)
            }
        return report
