import sys
import os

# 🔥 FORCE ADD backend/ TO PYTHON PATH
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))      # backend/api
BACKEND_DIR = os.path.dirname(CURRENT_DIR)                    # backend
sys.path.insert(0, BACKEND_DIR)

print("PYTHON PATH:", sys.path)  # debug

from flask import Flask, jsonify, Response, request
from flask_cors import CORS
import time
import os
import sys
import cv2
from collections import defaultdict
from analysis.video_analyzer import analyze_video_file
from run_system import process_frame, set_video_source
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)




# -------------------------------------------------
# Setup paths so backend modules are accessible
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from run_system import process_frame, set_video_source

# -------------------------------------------------
# Flask App Setup
# -------------------------------------------------
app = Flask(__name__)
CORS(app)

# -------------------------------------------------
# Global stores
# -------------------------------------------------
STUDENTS = {}          # live dashboard data
FINAL_REPORT = {}     # offline video report

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -------------------------------------------------
# Helper: Update live student data
# -------------------------------------------------
def update_student(student_id, state, score):
    STUDENTS[student_id] = {
        "state": state,
        "score": round(score, 2),
        "last_updated": time.time()
    }

# -------------------------------------------------
# API: System status
# -------------------------------------------------
@app.route("/status")
def status():
    return jsonify({
        "system": "running",
        "timestamp": time.time()
    })

# -------------------------------------------------
# API: Live students data (REAL-TIME)
# -------------------------------------------------
@app.route("/students")
def students():
    return jsonify(STUDENTS)

# -------------------------------------------------
# Video streaming generator (MJPEG)
# -------------------------------------------------
def generate_frames():
    while True:
        frame = process_frame(update_student)
        if frame is None:
            continue

        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes
            + b"\r\n"
        )

# -------------------------------------------------
# API: Live video feed
# -------------------------------------------------
@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# -------------------------------------------------
# API: Upload video (for OFFLINE analysis)
# -------------------------------------------------
@app.route("/upload_video", methods=["POST"])
def upload_video():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    video_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(video_path)

    # Reset data
    STUDENTS.clear()
    FINAL_REPORT.clear()

    # Switch to uploaded video
    set_video_source(video_path)

    return jsonify({
        "message": "Video uploaded successfully. Analysis started.",
        "video_path": video_path
    })

# -------------------------------------------------
# API: Analyze FULL video and generate report
# -------------------------------------------------
@app.route("/analyze_video", methods=["POST"])
def analyze_video():
    """
    Processes entire uploaded video and generates attention report
    """
    attention_log = defaultdict(lambda: {
        "Attentive": 0,
        "Partially Attentive": 0,
        "Not Attentive": 0,
        "total": 0
    })

    def collect(student_id, state, score):
        attention_log[student_id][state] += 1
        attention_log[student_id]["total"] += 1

    # Process frames until video ends
    while True:
        frame = process_frame(collect)
        if frame is None:
            break

    # Generate final report
    for sid, data in attention_log.items():
        total = data["total"]
        if total == 0:
            continue

        FINAL_REPORT[sid] = {
            "Attentive (%)": round((data["Attentive"] / total) * 100, 2),
            "Partially Attentive (%)": round((data["Partially Attentive"] / total) * 100, 2),
            "Not Attentive (%)": round((data["Not Attentive"] / total) * 100, 2)
        }

    return jsonify({
        "message": "Video analysis completed",
        "report": FINAL_REPORT
    })

# -------------------------------------------------
# API: Fetch final attention report
# -------------------------------------------------
@app.route("/report")
def get_report():
    return jsonify(FINAL_REPORT)

# -------------------------------------------------
# API: Switch back to webcam (LIVE MODE)
# -------------------------------------------------
@app.route("/use_webcam", methods=["POST"])
def use_webcam():
    STUDENTS.clear()
    FINAL_REPORT.clear()
    set_video_source(None)
    return jsonify({
        "message": "Switched back to live webcam"
    })

# -------------------------------------------------
# Run Flask App
# -------------------------------------------------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        threaded=True
    )
@app.route("/analyze_video", methods=["POST"])
def analyze_video():
    data = request.json
    video_path = data.get("video_path")

    if not video_path:
        return jsonify({"error": "Video path missing"}), 400

    report = analyze_video_file(video_path)

    return jsonify({
        "message": "Video analysis completed",
        "report": report
    })

