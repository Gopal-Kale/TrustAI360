
import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import { useAuth } from "../context/useAuth";
import { useTranslation } from "react-i18next";
import {
  getIncidents,
  createIncident,
  updateIncidentStatus,
  assignIncident,
  getIncidentHistory,
} from "../Services/incidentService";
import "./Incidents.css";

const STATUSES = [
  "REPORTED",
  "INVESTIGATING",
  "IN_PROGRESS",
  "RESOLVED",
  "CLOSED",
];

const SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

function formatDate(value, language) {
  if (!value) return "N/A";

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? "N/A"
    : date.toLocaleString(language);
}

function StatCard({ label, value, icon, color }) {
  return (
    <div className={`incident-stat-card ${color}`}>
      <div>
        <span>{label}</span>
        <h2>{value}</h2>
      </div>
      <span className="incident-stat-icon">{icon}</span>
    </div>
  );
}

export default function Incidents() {
  const { accessToken } = useAuth();
  const { t, i18n } = useTranslation();

  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [severityFilter, setSeverityFilter] = useState("ALL");

  const [showCreate, setShowCreate] = useState(false);
  const [selectedIncident, setSelectedIncident] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const [form, setForm] = useState({
    title: "",
    description: "",
    severity: "MEDIUM",
    assigned_to: "UNASSIGNED",
  });

  const [assigneeInput, setAssigneeInput] = useState("");

  const language = i18n.resolvedLanguage || i18n.language;

  const getStatusLabel = (value) =>
    t(`incidents.statuses.${value}`, { defaultValue: value });

  const getSeverityLabel = (value) =>
    t(`incidents.severities.${value}`, { defaultValue: value });

  // LOAD INCIDENTS
  const loadIncidents = useCallback(async () => {
    if (!accessToken) {
      setLoading(false);
      setError(t("incidents.authMissing"));
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response = await getIncidents(accessToken);

      if (response.status !== "success") {
        throw new Error(t("incidents.loadError"));
      }

      setIncidents(
        Array.isArray(response.incidents) ? response.incidents : []
      );
    } catch (err) {
      setError(err.message || t("incidents.loadError"));
    } finally {
      setLoading(false);
    }
  }, [accessToken, t]);

  // LOAD DATA WITHOUT SYNCHRONOUS EFFECT STATE UPDATE
  useEffect(() => {
    let active = true;

    Promise.resolve().then(() => {
      if (active) {
        loadIncidents();
      }
    });

    return () => {
      active = false;
    };
  }, [loadIncidents]);

  // INCIDENT STATISTICS
  const stats = useMemo(() => ({
    total: incidents.length,
    open: incidents.filter(
      (item) => !["RESOLVED", "CLOSED"].includes(item.status)
    ).length,
    critical: incidents.filter(
      (item) => item.severity === "CRITICAL"
    ).length,
    resolved: incidents.filter(
      (item) => ["RESOLVED", "CLOSED"].includes(item.status)
    ).length,
  }), [incidents]);

  // FILTER INCIDENTS
  const filteredIncidents = useMemo(() => {
    return incidents.filter((item) => {
      const matchesSearch =
        `${item.title} ${item.description} ${item.assigned_to}`
          .toLowerCase()
          .includes(search.toLowerCase());

      const matchesStatus =
        statusFilter === "ALL" || item.status === statusFilter;

      const matchesSeverity =
        severityFilter === "ALL" || item.severity === severityFilter;

      return matchesSearch && matchesStatus && matchesSeverity;
    });
  }, [incidents, search, statusFilter, severityFilter]);

  const handleFormChange = (event) => {
    setForm((previous) => ({
      ...previous,
      [event.target.name]: event.target.value,
    }));
  };

  // CREATE INCIDENT
  const handleCreate = async (event) => {
    event.preventDefault();

    if (!form.title.trim() || !form.description.trim()) {
      setError(t("incidents.requiredFields"));
      return;
    }

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      await createIncident(
        {
          title: form.title.trim(),
          description: form.description.trim(),
          severity: form.severity,
          assigned_to: form.assigned_to.trim() || "UNASSIGNED",
        },
        accessToken
      );

      setForm({
        title: "",
        description: "",
        severity: "MEDIUM",
        assigned_to: "UNASSIGNED",
      });

      setShowCreate(false);
      setSuccess(t("incidents.createSuccess"));

      await loadIncidents();
    } catch (err) {
      setError(err.message || t("incidents.createError"));
    } finally {
      setSubmitting(false);
    }
  };

  // UPDATE INCIDENT STATUS
  const handleStatusChange = async (incidentId, status) => {
    try {
      setError("");
      setSuccess("");

      await updateIncidentStatus(incidentId, status, accessToken);

      setSuccess(t("incidents.statusSuccess"));

      await loadIncidents();

      if (selectedIncident?.incident_id === incidentId) {
        const updated = await getIncidentHistory(incidentId, accessToken);
        setHistory(updated.history || []);
        setSelectedIncident((previous) =>
          previous ? { ...previous, status } : previous
        );
      }
    } catch (err) {
      setError(err.message || t("incidents.statusError"));
    }
  };

  // ASSIGN INCIDENT
  const handleAssign = async (incidentId) => {
    if (!assigneeInput.trim()) {
      setError(t("incidents.assigneeRequired"));
      return;
    }

    try {
      setError("");
      setSuccess("");

      await assignIncident(incidentId, assigneeInput.trim(), accessToken);

      setSuccess(t("incidents.assignSuccess"));
      setAssigneeInput("");

      await loadIncidents();

      const updated = await getIncidentHistory(incidentId, accessToken);
      setHistory(updated.history || []);

      const refreshed = await getIncidents(accessToken);
      const incident = refreshed.incidents?.find(
        (item) => item.incident_id === incidentId
      );

      if (incident) setSelectedIncident(incident);
    } catch (err) {
      setError(err.message || t("incidents.assignError"));
    }
  };

  // VIEW INCIDENT DETAILS
  const handleViewDetails = async (incident) => {
    setSelectedIncident(incident);
    setHistory([]);
    setAssigneeInput(incident.assigned_to || "");

    try {
      setHistoryLoading(true);
      setError("");

      const response = await getIncidentHistory(
        incident.incident_id,
        accessToken
      );

      setHistory(response.history || []);
    } catch (err) {
      setError(err.message || t("incidents.historyError"));
    } finally {
      setHistoryLoading(false);
    }
  };

  return (
    <div className="incidents-page">
      <div className="incidents-header">
        <div>
          <span className="incidents-eyebrow">
            {t("incidents.eyebrow")}
          </span>

          <h1>{t("incidents.title")}</h1>

          <p>{t("incidents.subtitle")}</p>
        </div>

        <button
          className="incident-primary-btn"
          type="button"
          onClick={() => {
            setError("");
            setShowCreate(true);
          }}
        >
          + {t("incidents.createIncident")}
        </button>
      </div>

      {error && (
        <div className="incident-alert error" role="alert">
          {error}
          <button type="button" onClick={() => setError("")}>×</button>
        </div>
      )}

      {success && (
        <div className="incident-alert success" role="status">
          {success}
          <button type="button" onClick={() => setSuccess("")}>×</button>
        </div>
      )}

      <div className="incident-stats-grid">
        <StatCard
          label={t("incidents.totalIncidents")}
          value={stats.total}
          icon="◈"
          color="blue"
        />

        <StatCard
          label={t("incidents.openIncidents")}
          value={stats.open}
          icon="◷"
          color="orange"
        />

        <StatCard
          label={t("incidents.criticalIncidents")}
          value={stats.critical}
          icon="!"
          color="red"
        />

        <StatCard
          label={t("incidents.resolvedIncidents")}
          value={stats.resolved}
          icon="✓"
          color="green"
        />
      </div>

      <section className="incident-panel">
        <div className="incident-panel-header">
          <div>
            <h2>{t("incidents.allIncidents")}</h2>
            <p>{t("incidents.panelDescription")}</p>
          </div>

          <button
            className="incident-refresh-btn"
            type="button"
            onClick={loadIncidents}
            disabled={loading}
          >
            ↻ {t("incidents.refresh")}
          </button>
        </div>

        <div className="incident-filters">
          <input
            type="search"
            placeholder={t("incidents.searchPlaceholder")}
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />

          <select
            value={statusFilter}
            onChange={(event) => setStatusFilter(event.target.value)}
          >
            <option value="ALL">{t("incidents.allStatuses")}</option>

            {STATUSES.map((status) => (
              <option key={status} value={status}>
                {getStatusLabel(status)}
              </option>
            ))}
          </select>

          <select
            value={severityFilter}
            onChange={(event) => setSeverityFilter(event.target.value)}
          >
            <option value="ALL">{t("incidents.allSeverities")}</option>

            {SEVERITIES.map((severity) => (
              <option key={severity} value={severity}>
                {getSeverityLabel(severity)}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <div className="incident-empty">
            {t("incidents.loading")}
          </div>
        ) : filteredIncidents.length === 0 ? (
          <div className="incident-empty">
            <span>◈</span>
            <h3>{t("incidents.noIncidents")}</h3>
            <p>{t("incidents.noIncidentsDescription")}</p>
          </div>
        ) : (
          <div className="incident-table-wrapper">
            <table className="incident-table">
              <thead>
                <tr>
                  <th>{t("incidents.incident")}</th>
                  <th>{t("incidents.severity")}</th>
                  <th>{t("incidents.status")}</th>
                  <th>{t("incidents.assignedTo")}</th>
                  <th>{t("incidents.created")}</th>
                  <th>{t("incidents.action")}</th>
                </tr>
              </thead>

              <tbody>
                {filteredIncidents.map((incident) => (
                  <tr key={incident.incident_id}>
                    <td>
                      <strong>{incident.title}</strong>
                      <small>{incident.description}</small>
                    </td>

                    <td>
                      <span
                        className={`incident-badge severity-${incident.severity?.toLowerCase()}`}
                      >
                        {getSeverityLabel(incident.severity)}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`incident-badge status-${incident.status?.toLowerCase()}`}
                      >
                        {getStatusLabel(incident.status)}
                      </span>
                    </td>

                    <td>
                      {incident.assigned_to || t("incidents.unassigned")}
                    </td>

                    <td>{formatDate(incident.created_at, language)}</td>

                    <td>
                      <button
                        className="incident-view-btn"
                        type="button"
                        onClick={() => handleViewDetails(incident)}
                      >
                        {t("incidents.viewDetails")}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {showCreate && (
        <div className="incident-modal-backdrop">
          <section className="incident-modal">
            <div className="incident-modal-heading">
              <div>
                <h2>{t("incidents.createTitle")}</h2>
                <p>{t("incidents.createDescription")}</p>
              </div>

              <button
                type="button"
                onClick={() => setShowCreate(false)}
              >
                ×
              </button>
            </div>

            <form onSubmit={handleCreate}>
              <label>{t("incidents.incidentTitle")}</label>

              <input
                name="title"
                value={form.title}
                onChange={handleFormChange}
                maxLength={200}
                required
                placeholder={t("incidents.enterTitle")}
              />

              <label>{t("incidents.description")}</label>

              <textarea
                name="description"
                value={form.description}
                onChange={handleFormChange}
                maxLength={2000}
                required
                rows={4}
                placeholder={t("incidents.describeIncident")}
              />

              <label>{t("incidents.severity")}</label>

              <select
                name="severity"
                value={form.severity}
                onChange={handleFormChange}
              >
                {SEVERITIES.map((severity) => (
                  <option key={severity} value={severity}>
                    {getSeverityLabel(severity)}
                  </option>
                ))}
              </select>

              <label>{t("incidents.assignTo")}</label>

              <input
                name="assigned_to"
                value={form.assigned_to}
                onChange={handleFormChange}
                maxLength={100}
                placeholder={t("incidents.assigneePlaceholder")}
              />

              <div className="incident-modal-actions">
                <button
                  type="button"
                  className="incident-secondary-btn"
                  onClick={() => setShowCreate(false)}
                >
                  {t("common.cancel")}
                </button>

                <button
                  type="submit"
                  className="incident-primary-btn"
                  disabled={submitting}
                >
                  {submitting
                    ? t("incidents.creating")
                    : t("incidents.createIncident")}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {selectedIncident && (
        <div className="incident-modal-backdrop">
          <section className="incident-modal incident-details-modal">
            <div className="incident-modal-heading">
              <div>
                <h2>{t("incidents.detailsTitle")}</h2>
                <p>{selectedIncident.title}</p>
              </div>

              <button
                type="button"
                onClick={() => setSelectedIncident(null)}
              >
                ×
              </button>
            </div>

            <div className="incident-detail-grid">
              <div>
                <span>{t("incidents.severity")}</span>
                <strong>
                  {getSeverityLabel(selectedIncident.severity)}
                </strong>
              </div>

              <div>
                <span>{t("incidents.reportedBy")}</span>
                <strong>
                  {selectedIncident.reported_by || t("incidents.notAvailable")}
                </strong>
              </div>

              <div>
                <span>{t("incidents.createdAt")}</span>
                <strong>
                  {formatDate(selectedIncident.created_at, language)}
                </strong>
              </div>

              <div>
                <span>{t("incidents.updatedAt")}</span>
                <strong>
                  {formatDate(selectedIncident.updated_at, language)}
                </strong>
              </div>
            </div>

            <div className="incident-detail-description">
              <span>{t("incidents.description")}</span>
              <p>
                {selectedIncident.description ||
                  t("incidents.noDescription")}
              </p>
            </div>

            <label>{t("incidents.updateStatus")}</label>

            <select
              value={selectedIncident.status}
              onChange={(event) =>
                handleStatusChange(
                  selectedIncident.incident_id,
                  event.target.value
                )
              }
            >
              {STATUSES.map((status) => (
                <option key={status} value={status}>
                  {getStatusLabel(status)}
                </option>
              ))}
            </select>

            <label>{t("incidents.assignedTo")}</label>

            <div className="incident-assign-row">
              <input
                value={assigneeInput}
                onChange={(event) => setAssigneeInput(event.target.value)}
                maxLength={100}
                placeholder={t("incidents.assigneeNamePlaceholder")}
              />

              <button
                className="incident-primary-btn"
                type="button"
                onClick={() => handleAssign(selectedIncident.incident_id)}
              >
                {t("incidents.assign")}
              </button>
            </div>

            <div className="incident-history">
              <h3>{t("incidents.historyTitle")}</h3>

              {historyLoading ? (
                <p>{t("incidents.loadingHistory")}</p>
              ) : history.length === 0 ? (
                <p>{t("incidents.noHistory")}</p>
              ) : (
                <div className="incident-history-list">
                  {history.map((item, index) => (
                    <div
                      className="incident-history-item"
                      key={`${item.timestamp}-${index}`}
                    >
                      <span className="history-dot"></span>

                      <div>
                        <strong>{item.action || "UPDATED"}</strong>

                        <p>
                          {item.details ||
                            item.new_status ||
                            item.new_assignee ||
                            ""}
                        </p>

                        <small>
                          {formatDate(item.timestamp, language)}
                        </small>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
