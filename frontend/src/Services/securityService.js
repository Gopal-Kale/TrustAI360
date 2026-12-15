
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function apiRequest(endpoint, accessToken) {
  if (!accessToken) {
    throw new Error("Authentication token is missing. Please login again.");
  }

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        Accept: "application/json",
      },
    });
  } catch {
    throw new Error("Unable to connect to the backend server.");
  }

  const text = await response.text();
  let data = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!response.ok) {
    const detail =
      typeof data === "object" && data !== null
        ? data.detail || data.message || data.error
        : data;

    throw new Error(
      typeof detail === "string" ? detail : "API request failed."
    );
  }

  return data;
}

export const getSecurityEvents = (token) =>
  apiRequest("/api/security/events", token);

export const getSecurityAlerts = (token) =>
  apiRequest("/api/security/alerts", token);
