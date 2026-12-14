import {
  mockAlerts,
  mockDashboard,
  mockMachines,
  mockPredictions,
  mockRecommendations,
} from './mock';

/**
 * Flip USE_MOCK to false when integrating with the live FactoryGuard backend.
 */
export const USE_MOCK = true;

export const API_BASE_URL = (
  import.meta.env.VITE_API_URL || 'http://localhost:8000'
).replace(/\/+$/, '');

const MOCK_LATENCY_MS = 280;

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function requestJson(path) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { Accept: 'application/json' },
  });
  if (!response.ok) {
    throw new Error(`API ${path} failed (${response.status} ${response.statusText})`);
  }
  return response.json();
}

export async function fetchDashboard() {
  if (USE_MOCK) {
    await delay(MOCK_LATENCY_MS);
    return mockDashboard;
  }
  return requestJson('/dashboard');
}

export async function fetchMachines() {
  if (USE_MOCK) {
    await delay(MOCK_LATENCY_MS);
    return mockMachines;
  }
  return requestJson('/machines');
}

export async function fetchPredictions() {
  if (USE_MOCK) {
    await delay(MOCK_LATENCY_MS);
    return mockPredictions;
  }
  return requestJson('/predictions');
}

export async function fetchAlerts() {
  if (USE_MOCK) {
    await delay(MOCK_LATENCY_MS);
    return mockAlerts;
  }
  return requestJson('/alerts');
}

export async function fetchRecommendations() {
  if (USE_MOCK) {
    await delay(MOCK_LATENCY_MS);
    return mockRecommendations;
  }
  return requestJson('/recommendations');
}

export async function fetchFactoryGuardSnapshot() {
  const [dashboard, machines, predictions, alerts, recommendations] =
    await Promise.all([
      fetchDashboard(),
      fetchMachines(),
      fetchPredictions(),
      fetchAlerts(),
      fetchRecommendations(),
    ]);

  return {
    dashboard,
    machines,
    predictions,
    alerts,
    recommendations,
  };
}
