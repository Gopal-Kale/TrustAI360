
import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../context/useAuth";
import { useTranslation } from "react-i18next";
import {
  getSecurityEvents,
  getSecurityAlerts,
} from "../Services/securityService";
import "./RiskMonitoring.css";

function RiskMonitoring() {
  const { accessToken } = useAuth();
  const { t } = useTranslation();

  const [events, setEvents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadSecurityData = useCallback(async () => {
    if (!accessToken) {
      setError(t("riskMonitoring.authMissing"));
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [eventResult, alertResult] = await Promise.all([
        getSecurityEvents(accessToken),
        getSecurityAlerts(accessToken),
      ]);

      setEvents(
        Array.isArray(eventResult?.events) ? eventResult.events : []
      );

      setAlerts(
        Array.isArray(alertResult?.alerts) ? alertResult.alerts : []
      );
    } catch (err) {
      setError(err.message || t("riskMonitoring.loadError"));
    } finally {
      setLoading(false);
    }
  }, [accessToken, t]);

  // LOAD SECURITY DATA
  useEffect(() => {
    let active = true;

    Promise.resolve().then(() => {
      if (active) {
        loadSecurityData();
      }
    });

    return () => {
      active = false;
    };
  }, [loadSecurityData]);

  const getRiskLevel = (item) =>
    String(item?.risk_level || item?.severity || "UNKNOWN").toUpperCase();

  const getRiskLabel = (level) => {
    const value = String(level).toUpperCase();

    return t(`riskMonitoring.levels.${value}`, {
      defaultValue: value,
    });
  };

  const getRiskClass = (level) => {
    const value = String(level).toLowerCase();

    if (value === "critical") return "risk-critical";
    if (value === "high") return "risk-high";
    if (value === "medium") return "risk-medium";
    if (value === "low") return "risk-low";

    return "risk-unknown";
  };

  const formatDate = (value) => {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return String(value);

    return date.toLocaleString();
  };

  const getDescription = (item) =>
    item?.description ||
    item?.message ||
    t("riskMonitoring.noDescription");

  const getEventType = (item) =>
    item?.event_type || item?.type || t("riskMonitoring.securityEvent");

  const getAlertStatus = (item) =>
    item?.status || item?.alert_status || "OPEN";

  const highCriticalCount = [...events, ...alerts].filter((item) =>
    ["HIGH", "CRITICAL"].includes(getRiskLevel(item))
  ).length;

  const openAlertsCount = alerts.filter((item) =>
    ["OPEN", "NEW", "ACTIVE"].includes(
      String(getAlertStatus(item)).toUpperCase()
    )
  ).length;

  if (loading) {
    return (
      <div className="risk-page">
        <div className="risk-state">
          {t("riskMonitoring.loading")}
        </div>
      </div>
    );
  }

  return (
    <div className="risk-page">
      <div className="risk-page-header">
        <div>
          <p className="risk-eyebrow">
            {t("riskMonitoring.eyebrow")}
          </p>

          <h1>{t("riskMonitoring.title")}</h1>

          <p className="risk-subtitle">
            {t("riskMonitoring.subtitle")}
          </p>
        </div>

        <button
          className="risk-refresh-btn"
          onClick={loadSecurityData}
          type="button"
        >
          ↻ {t("riskMonitoring.refresh")}
        </button>
      </div>

      {error && (
        <div className="risk-error">
          <span>{error}</span>

          <button onClick={loadSecurityData} type="button">
            {t("common.tryAgain")}
          </button>
        </div>
      )}

      <div className="risk-stats-grid">
        <div className="risk-stat-card">
          <span className="risk-stat-label">
            {t("riskMonitoring.totalEvents")}
          </span>

          <strong>{events.length}</strong>

          <span className="risk-stat-note">
            {t("riskMonitoring.eventsReceived")}
          </span>
        </div>

        <div className="risk-stat-card">
          <span className="risk-stat-label">
            {t("riskMonitoring.totalAlerts")}
          </span>

          <strong>{alerts.length}</strong>

          <span className="risk-stat-note">
            {t("riskMonitoring.alertsDetected")}
          </span>
        </div>

        <div className="risk-stat-card">
          <span className="risk-stat-label">
            {t("riskMonitoring.highCritical")}
          </span>

          <strong>{highCriticalCount}</strong>

          <span className="risk-stat-note">
            {t("riskMonitoring.highRiskRecords")}
          </span>
        </div>

        <div className="risk-stat-card">
          <span className="risk-stat-label">
            {t("riskMonitoring.openAlerts")}
          </span>

          <strong>{openAlertsCount}</strong>

          <span className="risk-stat-note">
            {t("riskMonitoring.alertsNeedAttention")}
          </span>
        </div>
      </div>

      <section className="risk-panel">
        <div className="risk-panel-header">
          <div>
            <h2>{t("riskMonitoring.securityEvents")}</h2>

            <p>{t("riskMonitoring.eventsSubtitle")}</p>
          </div>

          <span className="risk-count">
            {t("riskMonitoring.eventCount", {
              count: events.length,
            })}
          </span>
        </div>

        {events.length === 0 ? (
          <div className="risk-empty">
            {t("riskMonitoring.noEvents")}
          </div>
        ) : (
          <div className="risk-table-wrapper">
            <table className="risk-table">
              <thead>
                <tr>
                  <th>{t("riskMonitoring.eventType")}</th>
                  <th>{t("riskMonitoring.description")}</th>
                  <th>{t("riskMonitoring.riskLevel")}</th>
                  <th>{t("riskMonitoring.date")}</th>
                </tr>
              </thead>

              <tbody>
                {events.map((event, index) => (
                  <tr key={event.id || event.event_id || index}>
                    <td>{getEventType(event)}</td>

                    <td>{getDescription(event)}</td>

                    <td>
                      <span
                        className={`risk-badge ${getRiskClass(
                          getRiskLevel(event)
                        )}`}
                      >
                        {getRiskLabel(getRiskLevel(event))}
                      </span>
                    </td>

                    <td>
                      {formatDate(
                        event.created_at ||
                          event.timestamp ||
                          event.date
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="risk-panel">
        <div className="risk-panel-header">
          <div>
            <h2>{t("riskMonitoring.securityAlerts")}</h2>

            <p>{t("riskMonitoring.alertsSubtitle")}</p>
          </div>

          <span className="risk-count">
            {t("riskMonitoring.alertCount", {
              count: alerts.length,
            })}
          </span>
        </div>

        {alerts.length === 0 ? (
          <div className="risk-empty">
            {t("riskMonitoring.noAlerts")}
          </div>
        ) : (
          <div className="risk-table-wrapper">
            <table className="risk-table">
              <thead>
                <tr>
                  <th>{t("riskMonitoring.alertType")}</th>
                  <th>{t("riskMonitoring.description")}</th>
                  <th>{t("riskMonitoring.riskLevel")}</th>
                  <th>{t("riskMonitoring.status")}</th>
                  <th>{t("riskMonitoring.date")}</th>
                </tr>
              </thead>

              <tbody>
                {alerts.map((alert, index) => (
                  <tr key={alert.id || alert.alert_id || index}>
                    <td>{getEventType(alert)}</td>

                    <td>{getDescription(alert)}</td>

                    <td>
                      <span
                        className={`risk-badge ${getRiskClass(
                          getRiskLevel(alert)
                        )}`}
                      >
                        {getRiskLabel(getRiskLevel(alert))}
                      </span>
                    </td>

                    <td>{getAlertStatus(alert)}</td>

                    <td>
                      {formatDate(
                        alert.created_at ||
                          alert.timestamp ||
                          alert.date
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default RiskMonitoring;
