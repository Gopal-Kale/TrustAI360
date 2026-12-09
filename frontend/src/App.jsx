
import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [server, setServer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch(
          "http://127.0.0.1:8000/api/health"
        );

        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();
        setServer(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    checkBackend();
  }, []);

  return (
    <main className="app">
      <nav className="navbar">
        <h2>🛡️ TrustAI 360</h2>
        <span>AI Safety Platform</span>
      </nav>

      <section className="hero">
        <p className="tagline">
          TRUST • SAFETY • GOVERNANCE
        </p>

        <h1>
          Building a Safer
          <br />
          Artificial Intelligence Future.
        </h1>

        <p className="description">
          A multilingual AI safety and governance
          platform supporting English, Hindi and Marathi.
        </p>

        <div className="status-card">
          <h3>Backend Connection</h3>

          {loading && <p>Connecting to server...</p>}

          {error && (
            <p className="error">
              Connection failed: {error}
            </p>
          )}

          {server && (
            <>
              <p className="success">
                ● {server.status.toUpperCase()}
              </p>

              <p>{server.message}</p>

              <h4>Supported Languages</h4>

              <div className="languages">
                {server.supported_languages.map(
                  (language) => (
                    <span key={language}>
                      {language}
                    </span>
                  )
                )}
              </div>
            </>
          )}
        </div>
      </section>

      <footer>
        TrustAI 360 © 2026 | AI Safety & Governance
      </footer>
    </main>
  );
}

export default App;
