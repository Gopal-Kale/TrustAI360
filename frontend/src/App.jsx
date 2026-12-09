
import { useState } from "react";
import "./App.css";

const translations = {
  English: {
    overview: "Overview",
    risk: "Risk Monitoring",
    evaluation: "AI Evaluation",
    incidents: "Incidents",
    governance: "Governance",
    settings: "Settings",
    welcome: "Welcome to TrustAI 360",
    subtitle: "Monitor, evaluate and govern AI systems.",
    total: "Total AI Requests",
    safe: "Safe Requests",
    risks: "Risk Detected",
    incidentsCount: "Open Incidents",
    activity: "Recent Activity",
    system: "System Status",
    operational: "All Systems Operational",
    quick: "Platform Overview",
    search: "Search anything..."
  },
  Hindi: {
    overview: "डैशबोर्ड",
    risk: "जोखिम निगरानी",
    evaluation: "AI मूल्यांकन",
    incidents: "घटनाएँ",
    governance: "शासन",
    settings: "सेटिंग्स",
    welcome: "TrustAI 360 में आपका स्वागत है",
    subtitle: "AI सिस्टम की निगरानी और मूल्यांकन करें।",
    total: "कुल AI अनुरोध",
    safe: "सुरक्षित अनुरोध",
    risks: "जोखिम पाए गए",
    incidentsCount: "खुली घटनाएँ",
    activity: "हाल की गतिविधि",
    system: "सिस्टम स्थिति",
    operational: "सभी सिस्टम चालू हैं",
    quick: "प्लेटफ़ॉर्म अवलोकन",
    search: "कुछ भी खोजें..."
  },
  Marathi: {
    overview: "डॅशबोर्ड",
    risk: "जोखीम निरीक्षण",
    evaluation: "AI मूल्यांकन",
    incidents: "घटना व्यवस्थापन",
    governance: "प्रशासन",
    settings: "सेटिंग्ज",
    welcome: "TrustAI 360 मध्ये आपले स्वागत आहे",
    subtitle: "AI प्रणालींचे निरीक्षण आणि मूल्यांकन करा.",
    total: "एकूण AI विनंत्या",
    safe: "सुरक्षित विनंत्या",
    risks: "आढळलेले धोके",
    incidentsCount: "प्रलंबित घटना",
    activity: "अलीकडील गतिविधी",
    system: "सिस्टम स्थिती",
    operational: "सर्व सिस्टम कार्यरत आहेत",
    quick: "प्लॅटफॉर्म आढावा",
    search: "काहीही शोधा..."
  }
};

const navigation = [
  { key: "overview", icon: "▦" },
  { key: "risk", icon: "◈" },
  { key: "evaluation", icon: "◎" },
  { key: "incidents", icon: "⚑" },
  { key: "governance", icon: "▤" },
  { key: "settings", icon: "⚙" }
];

const metrics = [
  { key: "total", value: "12,450", change: "+12.5%", icon: "↗" },
  { key: "safe", value: "11,890", change: "95.5%", icon: "✓" },
  { key: "risks", value: "560", change: "4.5%", icon: "⚠" },
  { key: "incidentsCount", value: "08", change: "Needs review", icon: "!" }
];

function App() {
  const [language, setLanguage] = useState("English");
  const [activePage, setActivePage] = useState("overview");

  const t = translations[language];

  return (
    <div className="dashboard">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">🛡️</div>
          <div>
            <h2>TrustAI <span>360</span></h2>
            <small>AI TRUST PLATFORM</small>
          </div>
        </div>

        <p className="menu-heading">MAIN MENU</p>

        <nav>
          {navigation.map((item) => (
            <button
              key={item.key}
              className={
                activePage === item.key ? "nav-item active" : "nav-item"
              }
              onClick={() => setActivePage(item.key)}
            >
              <span>{item.icon}</span>
              {t[item.key]}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-label">
            <span>●</span> Secure Environment
          </div>
          <p>TrustAI 360 v1.0.0</p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <h3>{t[activePage]}</h3>
            <p>TrustAI 360 / {t[activePage]}</p>
          </div>

          <div className="top-actions">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              aria-label="Select language"
            >
              <option value="English">English</option>
              <option value="Hindi">हिन्दी</option>
              <option value="Marathi">मराठी</option>
            </select>

            <div className="profile">
              <span>GK</span>
              <div>
                <strong>Administrator</strong>
                <small>Platform Admin</small>
              </div>
            </div>
          </div>
        </header>

        <section className="content">

          <div className="welcome">
            <div>
              <p className="eyebrow">AI SAFETY & GOVERNANCE</p>
              <h1>{t.welcome}</h1>
              <p>{t.subtitle}</p>
            </div>
            <div className="welcome-icon">✦</div>
          </div>

          <h2 className="section-title">{t.quick}</h2>

          {/* Metrics */}
          <div className="metrics-grid">
            {metrics.map((metric) => (
              <div className="metric-card" key={metric.key}>
                <div className="metric-top">
                  <span>{t[metric.key]}</span>
                  <span className="metric-icon">{metric.icon}</span>
                </div>
                <h2>{metric.value}</h2>
                <small>{metric.change}</small>
              </div>
            ))}
          </div>

          {/* Activity and Status */}
          <div className="bottom-grid">

            <section className="panel">
              <h2>{t.activity}</h2>

              <div className="activity-item">
                <span className="activity-dot green"></span>
                <div>
                  <strong>AI safety check completed</strong>
                  <p>Sample activity · 5 minutes ago</p>
                </div>
              </div>

              <div className="activity-item">
                <span className="activity-dot orange"></span>
                <div>
                  <strong>Risk detected in sample request</strong>
                  <p>Sample activity · 20 minutes ago</p>
                </div>
              </div>

              <div className="activity-item">
                <span className="activity-dot blue"></span>
                <div>
                  <strong>Governance report generated</strong>
                  <p>Sample activity · 1 hour ago</p>
                </div>
              </div>
            </section>

            <section className="panel system-panel">
              <h2>{t.system}</h2>
              <div className="system-status">
                <span className="status-indicator"></span>
                <strong>{t.operational}</strong>
              </div>
              <p>Frontend: Running</p>
              <p>Backend: Connected in Day 1 integration</p>
              <p>Database: Not configured yet</p>
            </section>

          </div>

          <footer>
            TrustAI 360 © 2026 | Multilingual AI Safety Platform
          </footer>

        </section>
      </main>
    </div>
  );
}

export default App;
