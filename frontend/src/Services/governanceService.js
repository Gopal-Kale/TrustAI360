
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
// GOVERNANCE DASHBOARD APIs
// ================================

export const getGovernanceDashboard = (token) =>
  apiRequest("/api/governance/dashboard", token);

export const getGovernancePolicies = (token) =>
  apiRequest("/api/governance/policies", token);

// ================================
// COMPLIANCE APIs
// ================================

export const getComplianceRules = (token) =>
  apiRequest("/api/compliance/rules", token);

export const getComplianceReport = (token) =>
  apiRequest("/api/compliance/report", token);

export const getComplianceEvaluations = (token) =>
  apiRequest("/api/compliance/evaluations", token);

// ================================
// GOVERNANCE POLICY CRUD
// ================================

// CREATE POLICY
export const createGovernancePolicy = (token, payload) =>
  apiRequest("/api/governance/policies", token, "POST", payload);

// UPDATE POLICY
export const updateGovernancePolicy = (token, policyId, payload) =>
  apiRequest(
    `/api/governance/policies/${policyId}`,
    token,
    "PATCH",
    payload
  );

// DELETE POLICY
export const deleteGovernancePolicy = (token, policyId) =>
  apiRequest(
    `/api/governance/policies/${policyId}`,
    token,
    "DELETE"
  );

// ACTIVATE / DEACTIVATE POLICY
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
