
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function apiRequest(endpoint, accessToken, method = "GET", body = null) {
  if (!accessToken) {
    throw new Error("Authentication token is missing. Please login again.");
  }

  const options = {
    method,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
  };

  if (body !== null) {
    options.body = JSON.stringify(body);
  }

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, options);
  } catch (error) {
    throw new Error(
      "Unable to connect to the server. Please check your backend connection.",
      { cause: error }
    );
  }

  const responseText = await response.text();
  let data = null;

  if (responseText) {
    try {
      data = JSON.parse(responseText);
    } catch {
      data = responseText;
    }
  }

  if (!response.ok) {
    let errorMessage = "API request failed.";

    if (data && typeof data === "object") {
      const detail = data.detail || data.message || data.error;

      if (Array.isArray(detail)) {
        errorMessage = detail
          .map((item) =>
            typeof item === "string"
              ? item
              : item.msg || JSON.stringify(item)
          )
          .join(", ");
      } else if (typeof detail === "string") {
        errorMessage = detail;
      } else if (detail) {
        errorMessage = JSON.stringify(detail);
      }
    } else if (typeof data === "string" && data.trim()) {
      errorMessage = data;
    }

    throw new Error(errorMessage);
  }

  return data;
}

// ================================
// FILE DOWNLOAD HELPER
// ================================

async function downloadFile(endpoint, accessToken, fallbackFilename) {
  if (!accessToken) {
    throw new Error("Authentication token is missing. Please login again.");
  }

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        Accept: "application/pdf, text/csv, */*",
      },
    });
  } catch (error) {
    throw new Error(
      "Unable to connect to the server. Please check your backend connection.",
      { cause: error }
    );
  }

  if (!response.ok) {
    const responseText = await response.text();
    let errorMessage = "File download failed.";

    try {
      const data = JSON.parse(responseText);
      errorMessage =
        data.detail || data.message || data.error || errorMessage;
    } catch {
      if (responseText.trim()) {
        errorMessage = responseText;
      }
    }

    throw new Error(errorMessage);
  }

  const blob = await response.blob();
  const contentDisposition = response.headers.get("Content-Disposition");

  const filenameMatch = contentDisposition?.match(
    /filename\*?=(?:UTF-8''|")?([^";]+)/i
  );

  const filename = filenameMatch
    ? decodeURIComponent(filenameMatch[1].replace(/"/g, "").trim())
    : fallbackFilename;

  const fileUrl = window.URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = fileUrl;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();

  window.setTimeout(() => window.URL.revokeObjectURL(fileUrl), 1000);
}

// ================================
// GOVERNANCE DASHBOARD APIs
// ================================

export const getGovernanceDashboard = (token) =>
  apiRequest("/api/governance/dashboard", token);

export const getGovernancePolicies = (token) =>
  apiRequest("/api/governance/policies", token);

// ================================
// COMPLIANCE RULE APIs
// ================================

export const getComplianceRules = (token) =>
  apiRequest("/api/compliance/rules", token);

export const createComplianceRule = (token, payload) =>
  apiRequest("/api/compliance/rules", token, "POST", payload);

export const updateComplianceRule = (token, ruleId, payload) =>
  apiRequest(
    `/api/compliance/rules/${ruleId}`,
    token,
    "PATCH",
    payload
  );

export const deleteComplianceRule = (token, ruleId) =>
  apiRequest(
    `/api/compliance/rules/${ruleId}`,
    token,
    "DELETE"
  );

// ================================
// COMPLIANCE EVALUATION APIs
// ================================

export const evaluateCompliance = (token, inputText) =>
  apiRequest(
    "/api/compliance/evaluate",
    token,
    "POST",
    { input_text: inputText }
  );

export const getComplianceReport = (token) =>
  apiRequest("/api/compliance/report", token);

export const getComplianceEvaluations = (token) =>
  apiRequest("/api/compliance/evaluations", token);

// ================================
// COMPLIANCE PDF / CSV EXPORT
// ================================

export const downloadComplianceReportPDF = (token) =>
  downloadFile(
    "/api/compliance/report/export",
    token,
    "trustai360_compliance_report.pdf"
  );

export const downloadComplianceEvaluationsCSV = (token) =>
  downloadFile(
    "/api/compliance/evaluations/export",
    token,
    "compliance_evaluations.csv"
  );

// ================================
// GOVERNANCE POLICY CRUD
// ================================

export const createGovernancePolicy = (token, payload) =>
  apiRequest("/api/governance/policies", token, "POST", payload);

export const updateGovernancePolicy = (token, policyId, payload) =>
  apiRequest(
    `/api/governance/policies/${policyId}`,
    token,
    "PATCH",
    payload
  );

export const deleteGovernancePolicy = (token, policyId) =>
  apiRequest(
    `/api/governance/policies/${policyId}`,
    token,
    "DELETE"
  );

export const updateGovernancePolicyStatus = (token, policyId, isActive) =>
  apiRequest(
    `/api/governance/policies/${policyId}/status`,
    token,
    "PATCH",
    { is_active: isActive }
  );

// ================================
// AUDIT LOGS API
// ================================

export const getAuditLogs = (token) =>
  apiRequest("/api/audit-logs", token);
