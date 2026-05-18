"use client";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { formatNumber } from "@/lib/utils";

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass p-3 text-xs space-y-1">
      <p className="text-slate-400 font-medium">{label}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.color }}>
          {p.name}: <strong>{formatNumber(p.value)} PLN/m²</strong>
        </p>
      ))}
    </div>
  );
};

export default function PriceChart({ trends = [], cityStats = [] }) {
  // Build chart data — prefer trends (time-series), fall back to city comparison
  const data = trends.length > 0
    ? trends.map((t) => ({ name: t.date, "Avg PLN/m²": t.avg_price_per_sqm }))
    : cityStats.slice(0, 8).map((c) => ({
        name: c.city,
        "Avg PLN/m²": c.avg_price_per_sqm,
        "Min PLN/m²": Math.round(c.min_price / 60),
      }));

  if (!data.length) {
    return (
      <div className="glass p-6 flex items-center justify-center h-64">
        <p className="text-slate-500 text-sm">No trend data available yet</p>
      </div>
    );
  }

  return (
    <div className="glass p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="section-title">
            {trends.length > 0 ? "Price Trends Over Time" : "Price by City"}
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">Average PLN/m² across listings</p>
        </div>
        <span className="badge bg-brand-600/10 text-brand-300 border-brand-600/20">
          Live data
        </span>
      </div>
      <ResponsiveContainer width="100%" height={220}>
        <AreaChart data={data} margin={{ top: 4, right: 4, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="grad1" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%"  stopColor="#6366f1" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="grad2" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%"  stopColor="#06b6d4" stopOpacity={0.25} />
              <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false}
            tickFormatter={(v) => `${Math.round(v / 1000)}k`} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: 11, color: "#64748b" }} />
          <Area type="monotone" dataKey="Avg PLN/m²" stroke="#6366f1" strokeWidth={2}
            fill="url(#grad1)" dot={false} activeDot={{ r: 4, fill: "#6366f1" }} />
          {data[0]?.["Min PLN/m²"] !== undefined && (
            <Area type="monotone" dataKey="Min PLN/m²" stroke="#06b6d4" strokeWidth={1.5}
              fill="url(#grad2)" dot={false} activeDot={{ r: 3, fill: "#06b6d4" }} />
          )}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
