
import { useState, lazy, Suspense } from "react";
import { useTranslation } from "react-i18next";
import "./App.css";
import { useAuth } from "./context/useAuth";
import AuthPage from "./auth/AuthPage";
import AIEvaluation from "./Components/AIEvaluation";

const GovernanceDashboard = lazy(
  () => import("./Components/GovernanceDashboard")
);

const AuditLogs = lazy(
  () => import("./Components/AuditLogs")
);

const RiskMonitoring = lazy(
  () => import("./Components/RiskMonitoring")
);

const Incidents = lazy(
  () => import("./Components/Incidents")
);

const Settings = lazy(
  () => import("./Components/Settings")
);

const navigation = [
  { key: "overview", icon: "\u2302" },
  { key: "risk", icon: "\u25c8" },
  { key: "evaluation", icon: "\u25ce" },
  { key: "incidents", icon: "\u2691" },
  { key: "governance", icon: "\u25a4" },
  { key: "auditLogs", icon: "\u25f7" },
  { key: "settings", icon: "\u2699" }
];

const metrics = [
  {
    key: "total",
    value: "12,450",
    change: "+12.5%",
    icon: "\u2197",
    type: "blue"
  },
  {
    key: "safe",
    value: "11,890",
    change: "95.5%",
    icon: "\u2713",
    type: "green"
  },
  {
    key: "risks",
    value: "560",
    change: "4.5%",
    icon: "\u26a0",
    type: "orange"
  },
  {
    key: "incidents",
    value: "08",
    changeKey: "needsReview",
    icon: "!",
    type: "red"
  }
];

function App() {
  const { t } = useTranslation();
  const { user, loading } = useAuth();

  const [activePage, setActivePage] = useState("overview");
  const [menuOpen, setMenuOpen] = useState(false);

  const currentPageLabel = t(`menu.${activePage}`);

  if (loading) {
    return (
      <div className="auth-loading">
        {t("common.loading")} TrustAI 360...
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  return (
    <div className="dashboard">

      {/* SIDEBAR */}
      <aside className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}>

        <div className="brand">
          <div className="brand-icon">{"\u{1F6E1}"}</div>
          <div>
            <h2>TrustAI <span>360</span></h2>
            <small>{t("tagline")}</small>
          </div>
        </div>

        <div className="sidebar-divider"></div>

        <p className="menu-heading">{t("menu.heading")}</p>

        <nav className="sidebar-nav">
          {navigation.map((item) => (
            <button
              key={item.key}
              className={`nav-item ${
                activePage === item.key ? "active" : ""
              }`}
              onClick={() => {
                setActivePage(item.key);
                setMenuOpen(false);
              }}
              aria-current={
                activePage === item.key ? "page" : undefined
              }
            >
              <span className="nav-icon">{item.icon}</span>

              <span>{t(`menu.${item.key}`)}</span>

              {activePage === item.key && (
                <span className="nav-arrow">{"\u203a"}</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-box">
            <span className="security-dot"></span>
            <span>{t("common.secure")}</span>
          </div>

          <p>TrustAI 360 v1.0.0</p>
        </div>

      </aside>

      {/* MAIN AREA */}
      <div className="main-content">

        {/* PROFESSIONAL TOP HEADER */}
        <header className="topbar">

          <div className="topbar-left">

            <button
              className="menu-toggle"
              onClick={() => setMenuOpen(!menuOpen)}
              aria-label={t("common.toggleNavigation")}
              aria-expanded={menuOpen}
            >
              {"\u2630"}
            </button>

            <div>
              <h3>{currentPageLabel}</h3>
              <p>TrustAI 360 / {currentPageLabel}</p>
            </div>

          </div>

          <div className="topbar-brand-message">

            <div className="topbar-brand-icon">
              {"\u{1F6E1}"}
            </div>

            <div className="topbar-brand-text">
              <strong>
                Responsible AI. Transparent Decisions.
              </strong>

              <span>
                SAFETY <i>•</i> GOVERNANCE <i>•</i> TRUST
              </span>
            </div>

            <div className="topbar-platform-badge">
              <span className="topbar-platform-dot"></span>
              AI TRUST PLATFORM
            </div>

          </div>

        </header>

        {/* PAGE CONTENT */}
        <main className="content">

          {activePage === "risk" ? (

            <Suspense fallback={
              <div className="auth-loading">
                Loading Risk Monitoring...
              </div>
            }>
              <RiskMonitoring />
            </Suspense>

          ) : activePage === "evaluation" ? (

            <AIEvaluation />

          ) : activePage === "incidents" ? (

            <Suspense fallback={
              <div className="auth-loading">
                Loading Incident Management...
              </div>
            }>
              <Incidents />
            </Suspense>

          ) : activePage === "governance" ? (

            <Suspense fallback={
              <div className="auth-loading">
                {t("common.loadingGovernance")}
              </div>
            }>
              <GovernanceDashboard />
            </Suspense>

          ) : activePage === "auditLogs" ? (

            <Suspense fallback={
              <div className="auth-loading">
                {t("common.loadingAuditLogs")}
              </div>
            }>
              <AuditLogs />
            </Suspense>

          ) : activePage === "settings" ? (

            <Suspense fallback={
              <div className="auth-loading">
                Loading Settings...
              </div>
            }>
              <Settings />
            </Suspense>

          ) : (

            <>
              {/* OVERVIEW DASHBOARD */}

              <section className="welcome">

                <div className="welcome-text">

                  <div className="welcome-label">
                    <span className="welcome-dot"></span>
                    {t("dashboard.eyebrow")}
                  </div>

                  <h1>{t("dashboard.welcome")}</h1>
                  <p>{t("dashboard.subtitle")}</p>

                </div>

                <div className="welcome-graphic">
                  <div className="graphic-circle">
                    <span>{"\u2726"}</span>
                  </div>
                </div>

              </section>

              <section className="metrics-section">

                <div className="section-heading">

                  <div>
                    <h2>{t("dashboard.quick")}</h2>
                    <p>{t("dashboard.securityOverview")}</p>
                  </div>

                  <span className="live-indicator">
                    <span></span>
                    {t("dashboard.liveOverview")}
                  </span>

                </div>

                <div className="metrics-grid">

                  {metrics.map((metric) => (
                    <div
                      className="metric-card"
                      key={metric.key}
                    >

                      <div className="metric-top">

                        <span className="metric-label">
                          {t(`dashboard.${metric.key}`)}
                        </span>

                        <span className={`metric-icon ${metric.type}`}>
                          {metric.icon}
                        </span>

                      </div>

                      <h2>{metric.value}</h2>

                      <div className="metric-bottom">

                        <span className={`metric-change ${metric.type}`}>
                          {metric.changeKey
                            ? t(`dashboard.${metric.changeKey}`)
                            : metric.change}
                        </span>

                      </div>

                      <div className={`metric-line ${metric.type}`}></div>

                    </div>
                  ))}

                </div>

              </section>

              <div className="bottom-grid">

                <section className="panel activity-panel">

                  <div className="panel-heading">

                    <div>
                      <h2>{t("dashboard.activity")}</h2>
                      <p>{t("dashboard.latestUpdates")}</p>
                    </div>

                    <span className="panel-heading-icon">
                      {"\u25f7"}
                    </span>

                  </div>

                  <div className="activity-list">

                    <div className="activity-item">
                      <span className="activity-icon green">
                        {"\u2713"}
                      </span>

                      <div>
                        <strong>{t("activity.heading")}</strong>
                        <p>{t("activity.time1")}</p>
                      </div>
                    </div>

                    <div className="activity-item">
                      <span className="activity-icon orange">!</span>

                      <div>
                        <strong>{t("activity.risk")}</strong>
                        <p>{t("activity.time2")}</p>
                      </div>
                    </div>

                    <div className="activity-item">
                      <span className="activity-icon blue">
                        {"\u25a4"}
                      </span>

                      <div>
                        <strong>{t("activity.report")}</strong>
                        <p>{t("activity.time3")}</p>
                      </div>
                    </div>

                  </div>

                </section>

                <section className="panel system-panel">

                  <div className="panel-heading">

                    <div>
                      <h2>{t("dashboard.system")}</h2>
                      <p>
                        {t("dashboard.infrastructureMonitoring")}
                      </p>
                    </div>

                    <span className="panel-heading-icon">
                      {"\u2318"}
                    </span>

                  </div>

                  <div className="system-overview">

                    <span className="system-pulse"></span>

                    <div>
                      <strong>{t("dashboard.operational")}</strong>
                      <p>{t("dashboard.healthStatus")}</p>
                    </div>

                  </div>

                  <div className="system-details">

                    <div>
                      <span>{t("dashboard.frontend")}</span>
                      <strong className="status-running">
                        {"\u25cf"} {t("dashboard.running")}
                      </strong>
                    </div>

                    <div>
                      <span>{t("dashboard.backend")}</span>
                      <strong className="status-running">
                        {"\u25cf"} {t("dashboard.connected")}
                      </strong>
                    </div>

                    <div>
                      <span>{t("dashboard.database")}</span>
                      <strong className="status-pending">
                        {"\u25cf"} {t("dashboard.notConfigured")}
                      </strong>
                    </div>

                  </div>

                </section>

              </div>

              <footer className="footer">

                <span>
                  TrustAI 360 {"\u00a9"} 2026 | {t("tagline")}
                </span>

                <span>{t("dashboard.platformName")}</span>

              </footer>

            </>

          )}

        </main>

      </div>

      {menuOpen && (
        <button
          className="sidebar-overlay"
          onClick={() => setMenuOpen(false)}
          aria-label={t("common.closeNavigation")}
        />
      )}

    </div>
  );
}

export default App;
