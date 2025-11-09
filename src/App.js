import React, { useState } from "react";
import { config } from "./config";

function App() {
  const [apiUrl, setApiUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");
  const [error, setError] = useState("");

  const handleAnalyze = async () => {
    if (!apiUrl) return;

    setLoading(true);
    setError("");
    setResult("");

    try {
      const response = await fetch(config.API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          api_url: apiUrl,
          model: "amazon.titan-text-express-v1"
        })
      });

      const data = await response.json();
      console.log("🔍 Raw response from API:", data); // <-- for debugging

      // ✅ Titan-compatible response handling
      if (data.analysis_summary) {
        setResult(data.analysis_summary);
      } else if (data.results && Array.isArray(data.results) && data.results[0]?.outputText) {
        setResult(data.results[0].outputText);
      } else if (data.outputText) {
        setResult(data.outputText);
      } else if (data.body) {
        // Sometimes API Gateway wraps the JSON string in a 'body' key
        try {
          const body = JSON.parse(data.body);
          if (body.analysis_summary) setResult(body.analysis_summary);
          else if (body.results?.[0]?.outputText) setResult(body.results[0].outputText);
          else if (body.outputText) setResult(body.outputText);
          else setError("Unexpected Bedrock output structure.");
        } catch (e) {
          setError("Could not parse response body.");
        }
      } else if (data.error) {
        setError(data.error);
      } else {
        setError("Unexpected response from server.");
      }
    } catch (err) {
      setError(`Network or fetch error: ${err.message}`);
    }

    setLoading(false);
  };

  return (
    <div style={styles.container}>
      <h1 style={styles.title}>🧠 Data & Anomaly Analyst Agent</h1>
      <p style={styles.subtitle}>
        Enter a public API URL — the agent will fetch and analyse the data using <b>Amazon Titan</b>.
      </p>

      <input
        type="text"
        placeholder="e.g. https://api.weather.gov/gridpoints/MPX/107,71/forecast"
        value={apiUrl}
        onChange={(e) => setApiUrl(e.target.value)}
        style={styles.input}
      />

      <button
        onClick={handleAnalyze}
        disabled={loading || !apiUrl}
        style={styles.button}
      >
        {loading ? "Analyzing..." : "Analyze Data"}
      </button>

      {error && <p style={styles.error}>⚠️ {error}</p>}

      {result && (
        <div style={styles.card}>
          <h3 style={styles.cardTitle}>📊 Titan Analysis Result</h3>
          <pre style={styles.result}>{result}</pre>
        </div>
      )}

      <footer style={styles.footer}>
        Powered by <b>Amazon Bedrock</b> — Model: <code>amazon.titan-text-express-v1</code>
      </footer>
    </div>
  );
}

const styles = {
  container: {
    minHeight: "100vh",
    backgroundColor: "#f9fafb",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    padding: "40px",
    fontFamily: "'Inter', sans-serif"
  },
  title: {
    fontSize: "2rem",
    marginBottom: "10px",
    color: "#111827"
  },
  subtitle: {
    fontSize: "1rem",
    color: "#4b5563",
    textAlign: "center",
    maxWidth: "600px"
  },
  input: {
    width: "400px",
    padding: "10px",
    borderRadius: "8px",
    border: "1px solid #d1d5db",
    marginTop: "20px",
    marginBottom: "10px"
  },
  button: {
    backgroundColor: "#2563eb",
    color: "white",
    border: "none",
    borderRadius: "8px",
    padding: "10px 20px",
    cursor: "pointer",
    fontSize: "1rem"
  },
  card: {
    backgroundColor: "white",
    boxShadow: "0 2px 10px rgba(0,0,0,0.1)",
    borderRadius: "12px",
    padding: "20px",
    marginTop: "30px",
    width: "80%",
    maxWidth: "700px"
  },
  cardTitle: {
    marginBottom: "10px",
    color: "#111827"
  },
  result: {
    backgroundColor: "#f3f4f6",
    padding: "10px",
    borderRadius: "6px",
    whiteSpace: "pre-wrap",
    wordWrap: "break-word"
  },
  error: {
    color: "#dc2626",
    marginTop: "10px"
  },
  footer: {
    marginTop: "50px",
    fontSize: "0.9rem",
    color: "#6b7280"
  }
};

export default App;
