
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export async function evaluateAIText(text) {
  const response = await fetch(`${API_BASE_URL}/api/ai/evaluate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ text }),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = data.detail;

    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || String(item)).join(", ")
      : detail || data.message || "AI evaluation failed.";

    throw new Error(message);
  }

  return data;
}
