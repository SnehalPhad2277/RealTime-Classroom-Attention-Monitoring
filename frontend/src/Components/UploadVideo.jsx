import React, { useState } from "react";

function UploadVideo() {
  const [videoFile, setVideoFile] = useState(null);
  const [csvData, setCsvData] = useState([]);
  const [message, setMessage] = useState("");

  const handleFileChange = (e) => {
    setVideoFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!videoFile) {
      alert("Please select a video!");
      return;
    }

    const formData = new FormData();
    formData.append("video", videoFile);

    try {
      const res = await fetch("http://127.0.0.1:5000/upload-video", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setMessage(data.result);
      setCsvData(data.csv_data); // save CSV data for display
    } catch (err) {
      console.error(err);
      alert("Error uploading video");
    }
  };

  return (
    <div>
      <h2>Upload Video</h2>
      <input type="file" accept="video/mp4" onChange={handleFileChange} />
      <button onClick={handleUpload}>Upload</button>

      <p>{message}</p>

      {csvData.length > 0 && (
        <div>
          <h3>Frame-wise detections:</h3>
          <pre>{JSON.stringify(csvData, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}

export default UploadVideo;
