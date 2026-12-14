const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";
const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

async function request(path) {
  if (USE_MOCK) {
    throw new Error("Mock mode has no bundled fixture data. Set VITE_USE_MOCK=false.");
  }
  const response = await fetch(`${API_URL}${path}`);
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}): ${path}`);
  }
  return response.json();
}

export const getDashboard = () => request("/api/dashboard");
export const getMachines = () => request("/api/machines");
export const getAlerts = () => request("/api/alerts");
export const getRecommendations = () => request("/api/recommendations");

