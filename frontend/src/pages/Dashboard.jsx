import React, { useEffect, useState } from "react";
import "./Dashboard.css";

const BACKEND_URL = "http://127.0.0.1:5000";

function Dashboard() {
  const [students, setStudents] = useState({});
  const [report, setReport] = useState(null);
  const [message, setMessage] = useState("");
  const [backendStatus, setBackendStatus] = useState("connecting");

  // ------------------------------------
  // Live students polling (for webcam)
  // ------------------------------------
  useEffect(() => {
    const interval = setInterval(() => {
      fetch(`${BACKEND_URL}/students`)
        .then((res) => res.json())
        .then((data) => {
          setStudents(data);
          setBackendStatus("connected");
        })
        .catch(() => setBackendStatus("disconnected"));
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // ------------------------------------
  // Upload video
  // ------------------------------------
  const uploadVideo = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setMessage("Uploading video...");

    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${BACKEND_URL}/upload_video`, {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    setMessage(data.message);
    setReport(null);
  };

  // ------------------------------------
  // Analyze full uploaded video
  // ------------------------------------
  const analyzeVideo = async () => {
    setMessage("Analyzing video... Please wait.");

    const res = await fetch(`${BACKEND_URL}/analyze_video`, {
      method: "POST",
    });

    const data = await res.json();
    setReport(data.report);
    setMessage("Analysis completed.");
  };

  // ------------------------------------
  // Switch back to webcam
  // ------------------------------------
  const switchToWebcam = async () => {
    await fetch(`${BACKEND_URL}/use_webcam`, {
      method: "POST",
    });

    setReport(null);
    setMessage("Switched to live webcam.");
  };

  return (
    <div className="dashboard">
      <h1>Classroom Attention Monitoring System</h1>

      <p className={`status ${backendStatus}`}>
        Backend: {backendStatus}
      </p>

      {/* Controls */}
      <div className="controls">
        <input type="file" accept="video/*" onChange={uploadVideo} />
        <button onClick={analyzeVideo}>Analyze Uploaded Video</button>
        <button onClick={switchToWebcam}>Use Live Webcam</button>
      </div>

      {message && <p className="message">{message}</p>}

      {/* Video feed */}
      <div className="video-section">
        <h2>Video Feed</h2>
        <img
          src={`${BACKEND_URL}/video_feed`}
          alt="Video Feed"
          className="video-feed"
        />
      </div>

      {/* LIVE DATA (webcam mode) */}
      {!report && (
        <div className="students-section">
          <h2>Live Attention Status</h2>
          {Object.keys(students).length === 0 && (
            <p>No students detected yet.</p>
          )}

          <div className="students-container">
            {Object.entries(students).map(([id, s]) => (
              <div key={id} className={`student-card ${s.state}`}>
                <h3>Student {id}</h3>
                <p><b>Status:</b> {s.state}</p>
                <p><b>Score:</b> {(s.score * 100).toFixed(1)}%</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* FINAL REPORT (uploaded video mode) */}
      {report && (
        <div className="report-section">
          <h2>Final Attention Report</h2>

          <table>
            <thead>
              <tr>
                <th>Student ID</th>
                <th>Attentive (%)</th>
                <th>Partially Attentive (%)</th>
                <th>Not Attentive (%)</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(report).map(([id, r]) => (
                <tr key={id}>
                  <td>{id}</td>
                  <td>{r["Attentive (%)"]}</td>
                  <td>{r["Partially Attentive (%)"]}</td>
                  <td>{r["Not Attentive (%)"]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
