
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function incidentRequest(endpoint, token, options = {}) {
  if (!token) {
    throw new Error("Authentication token is missing. Please login again.");
  }

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...options.headers,
      },
    });
  } catch {
    throw new Error("Unable to connect to the backend server.");
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || "Incident request failed."
    );
  }

  return data;
}

export const getIncidents = (token) =>
  incidentRequest("/api/incidents", token);

export const getIncident = (incidentId, token) =>
  incidentRequest(`/api/incidents/${encodeURIComponent(incidentId)}`, token);

export const createIncident = (incidentData, token) =>
  incidentRequest("/api/incidents", token, {
    method: "POST",
    body: JSON.stringify(incidentData),
  });

export const updateIncidentStatus = (incidentId, status, token) =>
  incidentRequest(
    `/api/incidents/${encodeURIComponent(incidentId)}/status`,
    token,
    {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }
  );

export const assignIncident = (incidentId, assignedTo, token) =>
  incidentRequest(
    `/api/incidents/${encodeURIComponent(incidentId)}/assign`,
    token,
    {
      method: "PATCH",
      body: JSON.stringify({ assigned_to: assignedTo }),
    }
  );

export const getIncidentHistory = (incidentId, token) =>
  incidentRequest(
    `/api/incidents/${encodeURIComponent(incidentId)}/history`,
    token
  );
