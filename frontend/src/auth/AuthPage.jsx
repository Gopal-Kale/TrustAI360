
import { useState } from "react";
import "./Auth.css";

import Login from "./Login";
import Register from "./Register";

function AuthPage() {
  const [activeTab, setActiveTab] = useState("login");

  return (
    <main className="auth-page">
      <div className="auth-glow auth-glow-one" />
      <div className="auth-glow auth-glow-two" />

      <div className="auth-shell">

        <header className="auth-header">
          <div className="auth-brand">
            <span className="auth-brand-icon">🛡️</span>
            <span>
              TrustAI <strong>360</strong>
            </span>
          </div>

          <div className="auth-header-badge">
            <span className="auth-live-dot" />
            AI TRUST PLATFORM
          </div>
        </header>

        <section className="auth-main">

          <div className="auth-intro">
            <span className="auth-eyebrow">
              INTELLIGENT AI GOVERNANCE
            </span>

            <h1>
              Responsible AI.
              <br />
              <span>Transparent Decisions.</span>
            </h1>

            <p className="auth-description">
              Empowering a safer digital future through
              intelligent AI safety, security and
              transparent governance.
            </p>

            <div className="auth-features">
              <div className="auth-feature">
                <span className="auth-feature-icon">◈</span>
                <div>
                  <strong>AI SAFETY</strong>
                  <small>Responsible AI systems</small>
                </div>
              </div>

              <div className="auth-feature">
                <span className="auth-feature-icon">◇</span>
                <div>
                  <strong>GOVERNANCE</strong>
                  <small>Transparent decisions</small>
                </div>
              </div>

              <div className="auth-feature">
                <span className="auth-feature-icon">✧</span>
                <div>
                  <strong>TRUST</strong>
                  <small>Secure AI ecosystem</small>
                </div>
              </div>
            </div>
          </div>

          <div className="auth-form-panel">
            <div className="auth-card">

              <div className="auth-card-heading">
                <span className="auth-card-eyebrow">
                  {activeTab === "login"
                    ? "YOUR WORKSPACE AWAITS"
                    : "JOIN OUR PLATFORM"}
                </span>

                <h2>
                  {activeTab === "login"
                    ? "Welcome Back"
                    : "Create Your Account"}
                </h2>

                <p>
                  {activeTab === "login"
                    ? "Sign in to continue to your TrustAI workspace."
                    : "Get started with intelligent AI governance."}
                </p>
              </div>

              <div className="auth-tabs">
                <button
                  type="button"
                  onClick={() => setActiveTab("login")}
                  className={activeTab === "login" ? "active" : ""}
                  aria-selected={activeTab === "login"}
                >
                  Login
                </button>

                <button
                  type="button"
                  onClick={() => setActiveTab("register")}
                  className={activeTab === "register" ? "active" : ""}
                  aria-selected={activeTab === "register"}
                >
                  Register
                </button>
              </div>

              <div className="auth-form-content">
                {activeTab === "login" ? <Login /> : <Register />}
              </div>

              <div className="auth-security-note">
                <span>🔒</span>
                Secure Authentication · Protected Access
              </div>

            </div>
          </div>

        </section>

        <footer className="auth-footer">
          <span>SAFETY · GOVERNANCE · TRUST</span>
          <span>RESPONSIBLE AI FUTURE</span>
        </footer>

      </div>
    </main>
  );
}

export default AuthPage;
