
import { useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/useAuth";

import {
  getGovernanceDashboard,
  getGovernancePolicies,
  getComplianceRules,
  getComplianceReport,
  getComplianceEvaluations,
  getAuditLogs,
  createGovernancePolicy,
  updateGovernancePolicy,
  deleteGovernancePolicy,
  updateGovernancePolicyStatus,
  downloadComplianceReportPDF,
  downloadComplianceEvaluationsCSV,
} from "../Services/governanceService";

import "./GovernanceDashboard.css";

function GovernanceDashboard() {
  const { t, i18n } = useTranslation();
  const { accessToken } = useAuth();

  const [dashboard, setDashboard] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [rules, setRules] = useState([]);
  const [report, setReport] = useState(null);
  const [evaluations, setEvaluations] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [showPolicyForm, setShowPolicyForm] = useState(false);
  const [editingPolicy, setEditingPolicy] = useState(null);
  const [savingPolicy, setSavingPolicy] = useState(false);
  const [policyActionId, setPolicyActionId] = useState(null);
  const [formError, setFormError] = useState("");
  const [exporting, setExporting] = useState("");

  const [policyForm, setPolicyForm] = useState({
    policy_name: "",
    description: "",
    policy_type: "",
    rules: "{}",
  });

  // LOAD GOVERNANCE DATA
  const loadGovernanceData = useCallback(async () => {
    if (!accessToken) {
      setError(t("governance.loginAgain"));
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError("");

      const results = await Promise.all([
        getGovernanceDashboard(accessToken),
        getGovernancePolicies(accessToken),
        getComplianceRules(accessToken),
        getComplianceReport(accessToken),
        getComplianceEvaluations(accessToken),
        getAuditLogs(accessToken),
      ]);

      setDashboard(results[0]?.dashboard || null);
      setPolicies(results[1]?.policies || []);
      setRules(results[2]?.rules || []);
      setReport(results[3] || null);
      setEvaluations(results[4]?.evaluations || []);
      setAuditLogs(results[5]?.audit_logs || []);
    } catch (err) {
      console.error("Governance loading error:", err);
      setError(err.message || t("governance.loadError"));
    } finally {
      setLoading(false);
    }
  }, [accessToken, t]);

  useEffect(() => {
    let active = true;

    Promise.resolve().then(() => {
      if (active) {
        loadGovernanceData();
      }
    });

    return () => {
      active = false;
    };
  }, [loadGovernanceData]);

  // DOWNLOAD COMPLIANCE PDF
  const handleDownloadPDF = async () => {
    try {
      setExporting("pdf");
      await downloadComplianceReportPDF(accessToken);
    } catch (err) {
      console.error("PDF download error:", err);
      alert(err.message || "PDF download failed.");
    } finally {
      setExporting("");
    }
  };

  // DOWNLOAD COMPLIANCE CSV
  const handleDownloadCSV = async () => {
    try {
      setExporting("csv");
      await downloadComplianceEvaluationsCSV(accessToken);
    } catch (err) {
      console.error("CSV download error:", err);
      alert(err.message || "CSV download failed.");
    } finally {
      setExporting("");
    }
  };

  // OPEN ADD POLICY FORM
  const handleAddPolicy = () => {
    setEditingPolicy(null);

    setPolicyForm({
      policy_name: "",
      description: "",
      policy_type: "",
      rules: "{}",
    });

    setFormError("");
    setShowPolicyForm(true);
  };

  // OPEN EDIT POLICY FORM
  const handleEditPolicy = (policy) => {
    setEditingPolicy(policy);

    setPolicyForm({
      policy_name: policy.policy_name || "",
      description: policy.description || "",
      policy_type: policy.policy_type || "",
      rules: JSON.stringify(policy.rules || {}, null, 2),
    });

    setFormError("");
    setShowPolicyForm(true);
  };

  // HANDLE FORM INPUT
  const handlePolicyInput = (e) => {
    const { name, value } = e.target;

    setPolicyForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // CREATE / UPDATE POLICY
  const handlePolicySubmit = async (e) => {
    e.preventDefault();

    setFormError("");

    if (!policyForm.policy_name.trim()) {
      setFormError(t("governance.policyNameRequired"));
      return;
    }

    if (!policyForm.policy_type.trim()) {
      setFormError(t("governance.policyTypeRequired"));
      return;
    }

    let parsedRules;

    try {
      parsedRules = JSON.parse(policyForm.rules || "{}");
    } catch {
      setFormError(t("governance.invalidJSON"));
      return;
    }

    const payload = {
      policy_name: policyForm.policy_name.trim(),
      description: policyForm.description.trim(),
      policy_type: policyForm.policy_type.trim(),
      rules: parsedRules,
    };

    try {
      setSavingPolicy(true);

      if (editingPolicy) {
        await updateGovernancePolicy(
          accessToken,
          editingPolicy.id,
          payload
        );
      } else {
        await createGovernancePolicy(accessToken, payload);
      }

      setShowPolicyForm(false);
      setEditingPolicy(null);

      await loadGovernanceData();
    } catch (err) {
      console.error("Policy save error:", err);
      setFormError(err.message || t("governance.saveError"));
    } finally {
      setSavingPolicy(false);
    }
  };

  // DELETE POLICY
  const handleDeletePolicy = async (policy) => {
    const confirmed = window.confirm(
      t("governance.deleteConfirmation", {
        name: policy.policy_name,
      })
    );

    if (!confirmed) return;

    try {
      setPolicyActionId(policy.id);

      await deleteGovernancePolicy(accessToken, policy.id);

      await loadGovernanceData();
    } catch (err) {
      alert(err.message || t("governance.deleteError"));
    } finally {
      setPolicyActionId(null);
    }
  };

  // ACTIVATE / DEACTIVATE POLICY
  const handleTogglePolicyStatus = async (policy) => {
    try {
      setPolicyActionId(policy.id);

      await updateGovernancePolicyStatus(
        accessToken,
        policy.id,
        !policy.is_active
      );

      await loadGovernanceData();
    } catch (err) {
      alert(err.message || t("governance.statusError"));
    } finally {
      setPolicyActionId(null);
    }
  };

  // FORMAT AUDIT ACTION
  const formatAuditAction = (action) => {
    const normalizedAction = String(action || "UNKNOWN");

    return t(`governance.auditActions.${normalizedAction}`, {
      defaultValue: normalizedAction
        .replaceAll("_", " ")
        .toLowerCase()
        .replace(/\b\w/g, (char) => char.toUpperCase()),
    });
  };

  // TRANSLATE DATABASE VALUES
  const translateValue = (value) => {
    if (!value) return "—";

    return t(`governance.values.${String(value).toUpperCase()}`, {
      defaultValue: value,
    });
  };

  // FORMAT AUDIT DATE
  const formatAuditDate = (date) => {
    if (!date) return "—";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) {
      return "—";
    }

    const localeMap = {
      en: "en-IN",
      hi: "hi-IN",
      mr: "mr-IN",
    };

    const language = i18n.resolvedLanguage?.split("-")[0] || "en";

    return parsedDate.toLocaleString(
      localeMap[language] || "en-IN"
    );
  };

  // FORMAT AUDIT METADATA
  const formatAuditMetadata = (metadata) => {
    if (!metadata || typeof metadata !== "object") {
      return "—";
    }

    return JSON.stringify(metadata, null, 2);
  };

  const policyStats = dashboard?.policies || {};
  const ruleStats = dashboard?.compliance_rules || {};
  const evaluationStats = dashboard?.evaluations || {};

  const compliantCount = Number(evaluationStats.compliant ?? 0);
  const nonCompliantCount = Number(evaluationStats.non_compliant ?? 0);

  const completedEvaluations = compliantCount + nonCompliantCount;

  const compliancePercentage =
    completedEvaluations > 0
      ? ((compliantCount / completedEvaluations) * 100).toFixed(1)
      : "0.0";

  if (loading) {
    return (
      <div className="gov-state">
        <div className="gov-loader"></div>
        <p>{t("governance.loading")}</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="gov-state gov-error">
        <h3>{t("governance.loadFailed")}</h3>
        <p>{error}</p>
        <button onClick={loadGovernanceData} type="button">
          {t("common.tryAgain")}
        </button>
      </div>
    );
  }

  return (
    <main className="gov-page">

      {/* PAGE HEADER */}
      <section className="gov-hero">
        <div>
          <div className="gov-eyebrow">
            <span className="gov-live-dot"></span>
            {t("governance.eyebrow")}
          </div>

          <h1>{t("governance.title")}</h1>
          <p>{t("governance.subtitle")}</p>
        </div>

        <div style={{
          display: "flex",
          gap: "10px",
          flexWrap: "wrap",
          alignItems: "center"
        }}>
          <button
            type="button"
            onClick={handleDownloadPDF}
            disabled={exporting !== ""}
            style={{
              padding: "11px 16px",
              border: "none",
              borderRadius: "8px",
              background: "#dc2626",
              color: "#ffffff",
              fontWeight: "600",
              cursor: exporting ? "not-allowed" : "pointer",
              opacity: exporting ? 0.7 : 1
            }}
          >
            {exporting === "pdf" ? "Downloading..." : "Download PDF"}
          </button>

          <button
            type="button"
            onClick={handleDownloadCSV}
            disabled={exporting !== ""}
            style={{
              padding: "11px 16px",
              border: "none",
              borderRadius: "8px",
              background: "#15803d",
              color: "#ffffff",
              fontWeight: "600",
              cursor: exporting ? "not-allowed" : "pointer",
              opacity: exporting ? 0.7 : 1
            }}
          >
            {exporting === "csv" ? "Downloading..." : "Download CSV"}
          </button>

          <button
            className="gov-refresh-btn"
            onClick={loadGovernanceData}
            type="button"
          >
            <span>↻</span> {t("governance.refresh")}
          </button>
        </div>
      </section>

      {/* STATISTICS */}
      <section className="gov-stats-grid">

        <article className="gov-stat-card gov-blue">
          <div className="gov-stat-top">
            <span>{t("governance.totalPolicies")}</span>
            <div className="gov-stat-icon">¤</div>
          </div>

          <h2>{policyStats.total ?? 0}</h2>

          <div className="gov-stat-bottom">
            <span>
              {policyStats.active ?? 0} {t("governance.activePolicies")}
            </span>
          </div>
        </article>

        <article className="gov-stat-card gov-purple">
          <div className="gov-stat-top">
            <span>{t("governance.complianceRules")}</span>
            <div className="gov-stat-icon">◇</div>
          </div>

          <h2>{ruleStats.total ?? 0}</h2>

          <div className="gov-stat-bottom">
            <span>
              {ruleStats.active ?? 0} {t("governance.activeRules")}
            </span>
          </div>
        </article>

        <article className="gov-stat-card gov-orange">
          <div className="gov-stat-top">
            <span>{t("governance.totalEvaluations")}</span>
            <div className="gov-stat-icon">◎</div>
          </div>

          <h2>
            {evaluationStats.total ?? report?.total_evaluations ?? 0}
          </h2>

          <div className="gov-stat-bottom">
            <span>
              {compliantCount} {t("governance.compliantEvaluations")}
            </span>
          </div>
        </article>

        <article className="gov-stat-card gov-green">
          <div className="gov-stat-top">
            <span>{t("governance.complianceRate")}</span>
            <div className="gov-stat-icon">✓</div>
          </div>

          <h2>{compliancePercentage}%</h2>

          <div className="gov-progress-track">
            <div
              className="gov-progress-fill"
              style={{ width: `${compliancePercentage}%` }}
            ></div>
          </div>

          <div className="gov-stat-bottom">
            <span>{t("governance.completedEvaluations")}</span>
          </div>
        </article>

      </section>

      {/* POLICIES */}
      <section className="gov-panel">
        <div className="gov-panel-heading">
          <div>
            <span className="gov-section-label">
              {t("governance.policyManagement")}
            </span>
            <h2>{t("governance.policiesTitle")}</h2>
            <p>{t("governance.policiesDescription")}</p>
          </div>

          <div style={{
            display: "flex",
            alignItems: "center",
            gap: "12px",
            flexWrap: "wrap"
          }}>
            <span className="gov-count">
              {policies.length} {t("governance.policiesCount")}
            </span>

            <button
              type="button"
              onClick={handleAddPolicy}
              style={{
                padding: "10px 16px",
                border: "none",
                borderRadius: "8px",
                background: "#2563eb",
                color: "#ffffff",
                fontWeight: "600",
                cursor: "pointer"
              }}
            >
              + {t("governance.addPolicy")}
            </button>
          </div>
        </div>

        {policies.length === 0 ? (
          <div className="gov-empty">
            {t("governance.noPolicies")}
          </div>
        ) : (
          <div className="gov-table-scroll">
            <table className="gov-table">
              <thead>
                <tr>
                  <th>{t("governance.policyName")}</th>
                  <th>{t("governance.policyType")}</th>
                  <th>{t("governance.status")}</th>
                  <th>{t("governance.createdAt")}</th>
                  <th>{t("governance.actions")}</th>
                </tr>
              </thead>

              <tbody>
                {policies.map((policy) => (
                  <tr key={policy.id}>
                    <td>
                      <div className="gov-primary-cell">
                        <span className="gov-row-icon">¤</span>
                        <strong>
                          {policy.policy_name || t("governance.untitledPolicy")}
                        </strong>
                      </div>
                    </td>

                    <td>
                      <span className="gov-type-badge">
                        {translateValue(policy.policy_type || "GENERAL")}
                      </span>
                    </td>

                    <td>
                      <span className={
                        policy.is_active
                          ? "gov-status gov-active"
                          : "gov-status gov-inactive"
                      }>
                        <span></span>
                        {policy.is_active
                          ? t("governance.active")
                          : t("governance.inactive")}
                      </span>
                    </td>

                    <td>
                      {policy.created_at
                        ? new Date(policy.created_at).toLocaleDateString(
                            i18n.resolvedLanguage === "mr"
                              ? "mr-IN"
                              : i18n.resolvedLanguage === "hi"
                                ? "hi-IN"
                                : "en-IN"
                          )
                        : "—"}
                    </td>

                    <td>
                      <div style={{
                        display: "flex",
                        gap: "6px",
                        flexWrap: "wrap"
                      }}>
                        <button
                          type="button"
                          disabled={policyActionId === policy.id}
                          onClick={() => handleEditPolicy(policy)}
                        >
                          {t("common.edit")}
                        </button>

                        <button
                          type="button"
                          disabled={policyActionId === policy.id}
                          onClick={() => handleTogglePolicyStatus(policy)}
                        >
                          {policy.is_active
                            ? t("governance.deactivate")
                            : t("governance.activate")}
                        </button>

                        <button
                          type="button"
                          disabled={policyActionId === policy.id}
                          onClick={() => handleDeletePolicy(policy)}
                        >
                          {t("common.delete")}
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* COMPLIANCE RULES */}
      <section className="gov-panel">
        <div className="gov-panel-heading">
          <div>
            <span className="gov-section-label">
              {t("governance.ruleManagement")}
            </span>
            <h2>{t("governance.complianceRulesTitle")}</h2>
            <p>{t("governance.rulesDescription")}</p>
          </div>

          <span className="gov-count">
            {rules.length} {t("governance.rulesCount")}
          </span>
        </div>

        {rules.length === 0 ? (
          <div className="gov-empty">
            {t("governance.noRules")}
          </div>
        ) : (
          <div className="gov-table-scroll">
            <table className="gov-table">
              <thead>
                <tr>
                  <th>{t("governance.ruleName")}</th>
                  <th>{t("governance.category")}</th>
                  <th>{t("governance.severity")}</th>
                  <th>{t("governance.status")}</th>
                </tr>
              </thead>

              <tbody>
                {rules.map((rule) => (
                  <tr key={rule.id}>
                    <td>
                      <div className="gov-primary-cell">
                        <span className="gov-row-icon">◇</span>
                        <strong>{rule.rule_name}</strong>
                      </div>
                    </td>

                    <td>
                      <span className="gov-type-badge">
                        {translateValue(rule.category)}
                      </span>
                    </td>

                    <td>
                      <span className={`gov-severity gov-severity-${String(
                        rule.severity || "medium"
                      ).toLowerCase()}`}>
                        {translateValue(rule.severity || "MEDIUM")}
                      </span>
                    </td>

                    <td>
                      <span className={
                        rule.is_active
                          ? "gov-status gov-active"
                          : "gov-status gov-inactive"
                      }>
                        <span></span>
                        {rule.is_active
                          ? t("governance.active")
                          : t("governance.inactive")}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* EVALUATIONS */}
      <section className="gov-panel">
        <div className="gov-panel-heading">
          <div>
            <span className="gov-section-label">
              {t("governance.aiComplianceActivity")}
            </span>
            <h2>{t("governance.recentEvaluations")}</h2>
            <p>{t("governance.evaluationsDescription")}</p>
          </div>

          <span className="gov-count">
            {evaluations.length} {t("governance.evaluationsCount")}
          </span>
        </div>

        {evaluations.length === 0 ? (
          <div className="gov-empty">
            {t("governance.noEvaluations")}
          </div>
        ) : (
          <div className="gov-table-scroll">
            <table className="gov-table">
              <thead>
                <tr>
                  <th>{t("governance.inputSummary")}</th>
                  <th>{t("governance.complianceStatus")}</th>
                  <th>{t("governance.riskLevel")}</th>
                  <th>{t("governance.evaluatedAt")}</th>
                </tr>
              </thead>

              <tbody>
                {evaluations.slice(0, 10).map((evaluation) => (
                  <tr key={evaluation.id}>
                    <td className="gov-summary-cell">
                      {evaluation.input_summary || "—"}
                    </td>

                    <td>
                      <span className={`gov-result gov-result-${String(
                        evaluation.compliance_status || "pending"
                      ).toLowerCase()}`}>
                        {translateValue(
                          evaluation.compliance_status || "PENDING"
                        )}
                      </span>
                    </td>

                    <td>
                      <span className={`gov-severity gov-severity-${String(
                        evaluation.risk_level || "low"
                      ).toLowerCase()}`}>
                        {translateValue(evaluation.risk_level || "LOW")}
                      </span>
                    </td>

                    <td>
                      {evaluation.evaluated_at
                        ? new Date(evaluation.evaluated_at).toLocaleString(
                            i18n.resolvedLanguage === "mr"
                              ? "mr-IN"
                              : i18n.resolvedLanguage === "hi"
                                ? "hi-IN"
                                : "en-IN"
                          )
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* AUDIT LOGS */}
      <section className="gov-panel">
        <div className="gov-panel-heading">
          <div>
            <span className="gov-section-label">
              {t("governance.securityActivity")}
            </span>
            <h2>{t("governance.auditLogs")}</h2>
            <p>{t("governance.auditDescription")}</p>
          </div>

          <span className="gov-count">
            {auditLogs.length} {t("governance.auditLogsCount")}
          </span>
        </div>

        {auditLogs.length === 0 ? (
          <div className="gov-empty">
            {t("governance.noAuditLogs")}
          </div>
        ) : (
          <div className="gov-table-scroll">
            <table className="gov-table">
              <thead>
                <tr>
                  <th>{t("governance.action")}</th>
                  <th>{t("governance.entityType")}</th>
                  <th>{t("governance.entityId")}</th>
                  <th>{t("governance.actorId")}</th>
                  <th>{t("governance.metadata")}</th>
                  <th>{t("governance.createdAt")}</th>
                </tr>
              </thead>

              <tbody>
                {auditLogs.map((log) => (
                  <tr key={log.id}>
                    <td>
                      <strong>{formatAuditAction(log.action)}</strong>
                    </td>

                    <td>
                      <span className="gov-type-badge">
                        {translateValue(log.entity_type)}
                      </span>
                    </td>

                    <td>
                      <span
                        title={log.entity_id || ""}
                        style={{
                          display: "block",
                          maxWidth: "150px",
                          overflowWrap: "anywhere",
                          fontSize: "12px"
                        }}
                      >
                        {log.entity_id || "—"}
                      </span>
                    </td>

                    <td>
                      <span
                        title={log.actor_id || ""}
                        style={{
                          display: "block",
                          maxWidth: "150px",
                          overflowWrap: "anywhere",
                          fontSize: "12px"
                        }}
                      >
                        {log.actor_id || "—"}
                      </span>
                    </td>

                    <td>
                      <details>
                        <summary style={{
                          cursor: "pointer",
                          color: "#2563eb",
                          fontWeight: "600"
                        }}>
                          {t("governance.viewDetails")}
                        </summary>

                        <pre style={{
                          whiteSpace: "pre-wrap",
                          overflowWrap: "anywhere",
                          maxWidth: "260px",
                          fontSize: "12px",
                          padding: "10px",
                          background: "#f3f4f6",
                          color: "#111827",
                          borderRadius: "6px",
                          marginTop: "8px"
                        }}>
                          {formatAuditMetadata(log.metadata)}
                        </pre>
                      </details>
                    </td>

                    <td>{formatAuditDate(log.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* ADD / EDIT POLICY MODAL */}
      {showPolicyForm && (
        <div
          onClick={() => {
            if (!savingPolicy) setShowPolicyForm(false);
          }}
          style={{
            position: "fixed",
            inset: 0,
            background: "rgba(0, 0, 0, 0.65)",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            zIndex: 1000,
            padding: "20px",
            overflowY: "auto"
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              width: "100%",
              maxWidth: "550px",
              background: "#ffffff",
              color: "#111827",
              borderRadius: "14px",
              padding: "25px",
              boxShadow: "0 20px 60px rgba(0,0,0,0.25)",
              maxHeight: "90vh",
              overflowY: "auto"
            }}
          >
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: "20px"
            }}>
              <h2 style={{ margin: 0 }}>
                {editingPolicy
                  ? t("governance.editPolicy")
                  : t("governance.addNewPolicy")}
              </h2>

              <button
                type="button"
                disabled={savingPolicy}
                onClick={() => setShowPolicyForm(false)}
                style={{
                  border: "none",
                  background: "transparent",
                  fontSize: "24px",
                  cursor: "pointer"
                }}
              >
                ×
              </button>
            </div>

            <form onSubmit={handlePolicySubmit}>
              <div style={{ marginBottom: "15px" }}>
                <label>{t("governance.policyName")} *</label>
                <input
                  type="text"
                  name="policy_name"
                  value={policyForm.policy_name}
                  onChange={handlePolicyInput}
                  placeholder={t("governance.enterPolicyName")}
                  required
                  style={policyInputStyle}
                />
              </div>

              <div style={{ marginBottom: "15px" }}>
                <label>{t("governance.description")}</label>
                <textarea
                  name="description"
                  value={policyForm.description}
                  onChange={handlePolicyInput}
                  placeholder={t("governance.enterDescription")}
                  rows="3"
                  style={policyInputStyle}
                />
              </div>

              <div style={{ marginBottom: "15px" }}>
                <label>{t("governance.policyType")} *</label>
                <input
                  type="text"
                  name="policy_type"
                  value={policyForm.policy_type}
                  onChange={handlePolicyInput}
                  placeholder={t("governance.policyTypeExample")}
                  required
                  style={policyInputStyle}
                />
              </div>

              <div style={{ marginBottom: "15px" }}>
                <label>{t("governance.rulesJSON")}</label>
                <textarea
                  name="rules"
                  value={policyForm.rules}
                  onChange={handlePolicyInput}
                  placeholder='{"key": "value"}'
                  rows="6"
                  style={{
                    ...policyInputStyle,
                    fontFamily: "monospace"
                  }}
                />
              </div>

              {formError && (
                <p style={{
                  color: "#dc2626",
                  background: "#fee2e2",
                  padding: "10px",
                  borderRadius: "6px"
                }}>
                  {formError}
                </p>
              )}

              <div style={{
                display: "flex",
                justifyContent: "flex-end",
                gap: "10px",
                marginTop: "20px"
              }}>
                <button
                  type="button"
                  disabled={savingPolicy}
                  onClick={() => setShowPolicyForm(false)}
                >
                  {t("common.cancel")}
                </button>

                <button
                  type="submit"
                  disabled={savingPolicy}
                  style={{
                    padding: "10px 18px",
                    background: "#2563eb",
                    color: "#ffffff",
                    border: "none",
                    borderRadius: "7px",
                    cursor: savingPolicy ? "not-allowed" : "pointer"
                  }}
                >
                  {savingPolicy
                    ? t("common.saving")
                    : editingPolicy
                      ? t("governance.updatePolicy")
                      : t("governance.createPolicy")}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </main>
  );
}

const policyInputStyle = {
  display: "block",
  width: "100%",
  boxSizing: "border-box",
  padding: "11px",
  marginTop: "7px",
  border: "1px solid #d1d5db",
  borderRadius: "7px",
  fontSize: "14px",
  outline: "none"
};

export default GovernanceDashboard;
