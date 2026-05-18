/**
 * Frontend utility helpers.
 */

export function formatPrice(value, currency = "PLN") {
  if (value == null) return "—";
  return new Intl.NumberFormat("pl-PL", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatPricePerSqm(value) {
  if (value == null) return "—";
  return `${new Intl.NumberFormat("pl-PL", { maximumFractionDigits: 0 }).format(value)} PLN/m²`;
}

export function formatArea(value) {
  if (value == null) return "—";
  return `${value} m²`;
}

export function formatNumber(value) {
  if (value == null) return "—";
  return new Intl.NumberFormat("pl-PL").format(value);
}

export function formatDate(dateStr) {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

/** Investment score → color class */
export function scoreColor(score) {
  if (score == null) return "text-gray-400";
  if (score >= 75) return "text-accent-green";
  if (score >= 50) return "text-accent-yellow";
  return "text-accent-red";
}

/** Investment score → gradient ring color */
export function scoreRingColor(score) {
  if (score == null) return "#6b7280";
  if (score >= 75) return "#10b981";
  if (score >= 50) return "#f59e0b";
  return "#ef4444";
}

/** Investment score → label */
export function scoreLabel(score) {
  if (score == null) return "Unanalyzed";
  if (score >= 75) return "Excellent";
  if (score >= 60) return "Good";
  if (score >= 45) return "Average";
  return "Below Avg";
}

export function sourceColor(source) {
  const map = {
    otodom: "bg-brand-600/20 text-brand-300 border-brand-600/40",
    olx: "bg-cyan-500/20 text-cyan-300 border-cyan-500/40",
    test: "bg-gray-500/20 text-gray-300 border-gray-500/40",
  };
  return map[source] || "bg-gray-500/20 text-gray-300 border-gray-500/40";
}

export function propertyTypeIcon(type) {
  const map = { apartment: "🏢", house: "🏠", studio: "🛋️", land: "🌿" };
  return map[type] || "🏗️";
}

export function clamp(val, min, max) {
  return Math.min(Math.max(val, min), max);
}

export function truncate(str, n = 80) {
  if (!str) return "";
  return str.length > n ? str.slice(0, n) + "…" : str;
}
