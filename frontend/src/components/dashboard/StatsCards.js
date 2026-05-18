"use client";
import { formatPrice, formatPricePerSqm, formatNumber } from "@/lib/utils";
import { Building2, TrendingUp, AlertTriangle, Shield, MapPin, Database } from "lucide-react";

function StatCard({ icon: Icon, label, value, sub, color = "brand", trend }) {
  const colorMap = {
    brand:  { bg: "bg-brand-600/10",  icon: "text-brand-400",  border: "border-brand-600/20"  },
    green:  { bg: "bg-green-500/10",  icon: "text-green-400",  border: "border-green-500/20"  },
    yellow: { bg: "bg-yellow-500/10", icon: "text-yellow-400", border: "border-yellow-500/20" },
    red:    { bg: "bg-red-500/10",    icon: "text-red-400",    border: "border-red-500/20"    },
    cyan:   { bg: "bg-cyan-500/10",   icon: "text-cyan-400",   border: "border-cyan-500/20"   },
  };
  const c = colorMap[color] || colorMap.brand;

  return (
    <div className="stat-card">
      <div className="flex items-start justify-between">
        <div className={`w-10 h-10 rounded-lg ${c.bg} border ${c.border} flex items-center justify-center`}>
          <Icon size={18} className={c.icon} />
        </div>
        {trend != null && (
          <span className={`text-xs font-medium ${trend >= 0 ? "text-green-400" : "text-red-400"}`}>
            {trend >= 0 ? "+" : ""}{trend}%
          </span>
        )}
      </div>
      <div className="mt-3">
        <p className="text-2xl font-bold text-white tracking-tight">{value}</p>
        <p className="text-sm text-slate-400 mt-0.5">{label}</p>
        {sub && <p className="text-xs text-slate-600 mt-1">{sub}</p>}
      </div>
    </div>
  );
}

export default function StatsCards({ overview }) {
  if (!overview) {
    return (
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="glass p-5 h-32 skeleton" />
        ))}
      </div>
    );
  }

  const stats = [
    {
      icon: Building2,
      label: "Total Listings",
      value: formatNumber(overview.total_listings),
      sub: `${(overview.data_sources || []).join(", ")}`,
      color: "brand",
    },
    {
      icon: MapPin,
      label: "Cities Covered",
      value: overview.active_cities,
      sub: overview.top_city ? `Top: ${overview.top_city}` : "—",
      color: "cyan",
    },
    {
      icon: TrendingUp,
      label: "Avg Price/m²",
      value: `${formatNumber(overview.avg_price_per_sqm)} PLN`,
      sub: "Market average",
      color: "green",
    },
    {
      icon: TrendingUp,
      label: "Median Price",
      value: formatPrice(overview.median_price),
      sub: "All listings",
      color: "brand",
    },
    {
      icon: AlertTriangle,
      label: "Anomalies",
      value: overview.anomalies_detected,
      sub: "Price outliers",
      color: "yellow",
    },
    {
      icon: Shield,
      label: "Scam Alerts",
      value: overview.scam_alerts,
      sub: "Verify before contact",
      color: "red",
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
      {stats.map((s) => <StatCard key={s.label} {...s} />)}
    </div>
  );
}
