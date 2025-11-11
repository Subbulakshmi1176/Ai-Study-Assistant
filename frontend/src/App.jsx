import React, { useState } from "react";

export default function App() {

  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [result, setResult] = useState(null);

  // ✅ Load backend URL from .env
  const API = import.meta.env.VITE_BACKEND_URL;

  async function sendAudio(f) {
    setStatus("Uploading...");

    const fd = new FormData();
    fd.append("audio", f);

    try {
      const res = await fetch(`${API}/analyze`, {
        method: "POST",
        body: fd,
      });

      const json = await res.json();

      if (res.ok) {
        setResult(json);
        setStatus("Done ✅");
      } else {
        setStatus("Error: " + (json.error || "Unknown"));
      }

    } catch (error) {
      setStatus("Network error: " + error.message);
    }
  }

  function onFileChange(e) {
    const f = e.target.files[0];
    setFile(f);
  }

  return (
    <div style={{ fontFamily: "Arial", padding: 20, maxWidth: 700 }}>
      <h1>AI Emotion-Aware Study Assistant</h1>

      <p>Upload your voice (2–10 seconds). Formats: WAV, MP3.</p>

      <input type="file" accept="audio/*" onChange={onFileChange} />

      <br /><br />

      <button
        disabled={!file}
        onClick={() => sendAudio(file)}
        style={{
          padding: "10px 20px",
          cursor: file ? "pointer" : "not-allowed",
        }}
      >
        Analyze Emotion
      </button>

      <br /><br />

      <div>
        <strong>Status:</strong> {status}
      </div>

      {result && (
        <div
          style={{
            marginTop: 20,
            padding: 15,
            border: "1px solid #ccc",
            borderRadius: 8,
          }}
        >
          <h3>
            Detected Emotion: <span>{result.emotion}</span>{" "}
            <small>({result.confidence})</small>
          </h3>

          <h4>{result.suggestion.title}</h4>
          <p>{result.suggestion.text}</p>

          <details>
            <summary>Debug: Scores & Features</summary>
            <pre>{JSON.stringify(result.scores, null, 2)}</pre>
            <pre>{JSON.stringify(result.features, null, 2)}</pre>
          </details>
        </div>
      )}
    </div>
  );
}
