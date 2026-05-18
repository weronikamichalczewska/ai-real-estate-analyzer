/**
 * API client for the AI Real Estate Analyzer backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  try {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...options.headers },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }
    return res.json();
  } catch (e) {
    console.error(`API error [${path}]:`, e.message);
    throw e;
  }
}

function buildQuery(params) {
  const q = Object.entries(params)
    .filter(([, v]) => v !== null && v !== undefined && v !== "")
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
    .join("&");
  return q ? `?${q}` : "";
}

// ── Properties ──────────────────────────────
export const api = {
  properties: {
    list: (params = {}) => request(`/api/properties${buildQuery(params)}`),
    get: (id) => request(`/api/properties/${id}`),
    search: (q, params = {}) => request(`/api/properties/search${buildQuery({ q, ...params })}`),
    triggerScrape: (cities) =>
      request("/api/properties/scrape", {
        method: "POST",
        body: JSON.stringify({ cities }),
      }),
  },

  // ── Analytics ──────────────────────────────
  analytics: {
    overview: () => request("/api/analytics/overview"),
    cities: () => request("/api/analytics/cities"),
    priceDistribution: (params = {}) =>
      request(`/api/analytics/price-distribution${buildQuery(params)}`),
    heatmap: () => request("/api/analytics/heatmap"),
    topInvestments: (limit = 10) =>
      request(`/api/analytics/top-investments${buildQuery({ limit })}`),
    trends: () => request("/api/analytics/trends"),
  },

  // ── AI ────────────────────────────────────
  ai: {
    anomalies: (limit = 20) =>
      request(`/api/ai/anomalies${buildQuery({ limit })}`),
    scamAlerts: (limit = 20) =>
      request(`/api/ai/scam-alerts${buildQuery({ limit })}`),
    score: (id) => request(`/api/ai/score/${id}`),
    runAnalysis: () => request("/api/ai/analyze", { method: "POST" }),
    rebuildSearchIndex: () =>
      request("/api/ai/rebuild-search-index", { method: "POST" }),
  },

  health: () => request("/health"),
};

export default api;
