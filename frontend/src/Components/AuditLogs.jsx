
import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../context/useAuth";
import { getAuditLogs } from "../Services/governanceService";
import { useTranslation } from "react-i18next";
import "./AuditLogs.css";

function AuditLogs() {
  const { accessToken } = useAuth();
  const { t, i18n } = useTranslation();

  const [logs, setLogs] = useState([]);
  const [totalLogs, setTotalLogs] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [actionFilter, setActionFilter] = useState("ALL");

  const language = i18n.resolvedLanguage || i18n.language;

  const loadAuditLogs = useCallback(async () => {
    if (!accessToken) {
      setError(t("audit.loginAgain"));
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response = await getAuditLogs(accessToken);

      setLogs(response.audit_logs || []);
      setTotalLogs(response.total_logs || 0);
    } catch (err) {
      console.error("Audit logs loading error:", err);
      setError(err.message || t("audit.loadFailed"));
    } finally {
      setLoading(false);
    }
  }, [accessToken, t]);

  useEffect(() => {
    let active = true;

    const load = async () => {
      if (active) {
        await loadAuditLogs();
      }
    };

    void load();

    return () => {
      active = false;
    };
  }, [loadAuditLogs]);

  const filteredLogs = logs.filter((log) => {
    const searchText = search.toLowerCase();

    const matchesSearch =
      (log.action || "").toLowerCase().includes(searchText) ||
      (log.entity_type || "").toLowerCase().includes(searchText) ||
      (log.actor_id || "").toLowerCase().includes(searchText) ||
      (log.entity_id || "").toLowerCase().includes(searchText);

    const matchesAction =
      actionFilter === "ALL" || log.action === actionFilter;

    return matchesSearch && matchesAction;
  });

  const uniqueActions = [
    ...new Set(logs.map((log) => log.action).filter(Boolean)),
  ];

  const getActionClass = (action) => {
    if (action?.includes("CREATED")) return "audit-action-created";
    if (action?.includes("UPDATED")) return "audit-action-updated";
    if (action?.includes("DELETED")) return "audit-action-deleted";
    if (action?.includes("ASSIGNED")) return "audit-action-assigned";
    if (action?.includes("COMPLETED")) return "audit-action-completed";

    return "audit-action-default";
  };

  const formatAction = (action) => {
    if (!action) return t("audit.unknown");

    return t(`audit.actions.${action}`, {
      defaultValue: action,
    });
  };

  const formatEntity = (entity) => {
    if (!entity) return "—";

    return t(`audit.entities.${entity}`, {
      defaultValue: entity,
    });
  };

  const formatDate = (date) => {
    if (!date) return "—";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) return "—";

    const localeMap = {
      en: "en-IN",
      hi: "hi-IN",
      mr: "mr-IN",
    };

    const locale = localeMap[language?.split("-")[0]] || "en-IN";

    return parsedDate.toLocaleString(locale);
  };

  if (loading) {
    return (
      <div className="audit-state">
        <div className="audit-loader"></div>
        <p>{t("audit.loading")}</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="audit-state audit-error">
        <h3>{t("audit.unableToLoad")}</h3>
        <p>{error}</p>
        <button onClick={loadAuditLogs} type="button">
          {t("common.tryAgain")}
        </button>
      </div>
    );
  }

  return (
    <main className="audit-page">
      <section className="audit-hero">
        <div>
          <div className="audit-eyebrow">
            <span className="audit-live-dot"></span>
            {t("audit.securityGovernance")}
          </div>

          <h1>{t("audit.title")}</h1>
          <p>{t("audit.description")}</p>
        </div>

        <button
          className="audit-refresh-btn"
          type="button"
          onClick={loadAuditLogs}
        >
          <span>↻</span> {t("audit.refreshLogs")}
        </button>
      </section>

      <section className="audit-stats-grid">
        <article className="audit-stat-card audit-blue">
          <div className="audit-stat-top">
            <span>{t("audit.totalEvents")}</span>
            <div className="audit-stat-icon">▤</div>
          </div>

          <h2>{totalLogs}</h2>
          <p>{t("audit.recordedActivities")}</p>
        </article>

        <article className="audit-stat-card audit-purple">
          <div className="audit-stat-top">
            <span>{t("audit.eventTypes")}</span>
            <div className="audit-stat-icon">◇</div>
          </div>

          <h2>{uniqueActions.length}</h2>
          <p>{t("audit.uniqueCategories")}</p>
        </article>

        <article className="audit-stat-card audit-green">
          <div className="audit-stat-top">
            <span>{t("audit.governanceEvents")}</span>
            <div className="audit-stat-icon">✓</div>
          </div>

          <h2>
            {logs.filter(
              (log) => log.entity_type === "governance_policy"
            ).length}
          </h2>

          <p>{t("audit.policyActivities")}</p>
        </article>

        <article className="audit-stat-card audit-orange">
          <div className="audit-stat-top">
            <span>{t("audit.incidentEvents")}</span>
            <div className="audit-stat-icon">◎</div>
          </div>

          <h2>
            {logs.filter(
              (log) => log.entity_type === "incident"
            ).length}
          </h2>

          <p>{t("audit.incidentActivities")}</p>
        </article>
      </section>

      <section className="audit-panel">
        <div className="audit-panel-heading">
          <div>
            <span className="audit-section-label">
              {t("audit.activityMonitoring")}
            </span>

            <h2>{t("audit.systemActivityHistory")}</h2>
            <p>{t("audit.reviewDescription")}</p>
          </div>

          <span className="audit-count">
            {t("audit.records", { count: filteredLogs.length })}
          </span>
        </div>

        <div className="audit-toolbar">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t("audit.searchPlaceholder")}
            aria-label={t("audit.searchLabel")}
          />

          <select
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            aria-label={t("audit.filterLabel")}
          >
            <option value="ALL">{t("audit.allActions")}</option>

            {uniqueActions.map((action) => (
              <option key={action} value={action}>
                {formatAction(action)}
              </option>
            ))}
          </select>
        </div>

        {filteredLogs.length === 0 ? (
          <div className="audit-empty">
            {t("audit.noLogs")}
          </div>
        ) : (
          <div className="audit-table-scroll">
            <table className="audit-table">
              <thead>
                <tr>
                  <th>{t("audit.action")}</th>
                  <th>{t("audit.entityType")}</th>
                  <th>{t("audit.actorId")}</th>
                  <th>{t("audit.entityId")}</th>
                  <th>{t("audit.metadata")}</th>
                  <th>{t("audit.timestamp")}</th>
                </tr>
              </thead>

              <tbody>
                {filteredLogs.map((log) => (
                  <tr key={log.id}>
                    <td>
                      <span
                        className={`audit-action ${getActionClass(log.action)}`}
                      >
                        {formatAction(log.action)}
                      </span>
                    </td>

                    <td>
                      <span className="audit-entity">
                        {formatEntity(log.entity_type)}
                      </span>
                    </td>

                    <td>
                      <span className="audit-id" title={log.actor_id}>
                        {log.actor_id || "—"}
                      </span>
                    </td>

                    <td>
                      <span className="audit-id" title={log.entity_id}>
                        {log.entity_id || "—"}
                      </span>
                    </td>

                    <td>
                      <details className="audit-metadata">
                        <summary>{t("audit.viewDetails")}</summary>

                        <pre>
                          {JSON.stringify(log.metadata || {}, null, 2)}
                        </pre>
                      </details>
                    </td>

                    <td className="audit-date">
                      {formatDate(log.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <div className="audit-footer">
        <span className="audit-footer-dot"></span>
        {t("audit.footer")}
      </div>
    </main>
  );
}

export default AuditLogs;
