"use client";
import { useState, useEffect } from "react";
import AppShell from "@/components/layout/AppShell";
import { api } from "@/lib/api";
import { formatPrice, formatPricePerSqm, formatNumber } from "@/lib/utils";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  Cell,
} from "recharts";
import Link from "next/link";
import ScoreBadge from "@/components/ai/ScoreBadge";

const GRADIENT_COLORS = ["#6366f1","#818cf8","#06b6d4","#10b981","#f59e0b","#ef4444","#8b5cf6","#ec4899"];

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass p-3 text-xs">
      <p className="text-slate-300 font-medium mb-1">{label}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.color || "#6366f1" }}>
          {p.name}: <strong>{formatNumber(p.value)}</strong>
        </p>
      ))}
    </div>
  );
};

export default function AnalyticsPage() {
  const [cityStats, setCityStats] = useState([]);
  const [distribution, setDistribution] = useState([]);
  const [topInvestments, setTopInvestments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const [cities, dist, top] = await Promise.allSettled([
        api.analytics.cities(),
        api.analytics.priceDistribution({ buckets: 10 }),
        api.analytics.topInvestments(8),
      ]);
      if (cities.status === "fulfilled") setCityStats(cities.value || []);
      if (dist.status === "fulfilled") setDistribution(dist.value || []);
      if (top.status === "fulfilled") setTopInvestments(top.value || []);
      setLoading(false);
    }
    load();
  }, []);

  const cityChartData = cityStats.map((c) => ({
    name: c.city,
    "Avg PLN/m²": Math.round(c.avg_price_per_sqm),
    Listings: c.count,
  }));

  const distChartData = distribution.map((b) => ({
    name: `${Math.round(b.bucket_start / 1000)}k`,
    count: b.count,
  }));

  return (
    <AppShell title="Analytics" subtitle="Market statistics and investment insights">
      {loading ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {[1,2,3,4].map(i => <div key={i} className="glass h-72 skeleton rounded-xl" />)}
        </div>
      ) : (
        <div className="space-y-6">
          {/* City price per sqm */}
          <div className="glass p-6">
            <h2 className="section-title mb-1">Average Price per m² by City</h2>
            <p className="text-xs text-slate-500 mb-5">Comparison across all scraped markets</p>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={cityChartData} margin={{ top: 4, right: 4, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#64748b" }} axisLine={false} tickLine={false}
                  tickFormatter={(v) => `${(v/1000).toFixed(0)}k`} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="Avg PLN/m²" radius={[4,4,0,0]}>
                  {cityChartData.map((_, i) => (
                    <Cell key={i} fill={GRADIENT_COLORS[i % GRADIENT_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Price distribution histogram */}
            <div className="glass p-6">
              <h2 className="section-title mb-1">Price Distribution</h2>
              <p className="text-xs text-slate-500 mb-5">Number of listings by price bracket</p>
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={distChartData} margin={{ top: 4, right: 4, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
                  <XAxis dataKey="name" tick={{ fontSize: 10, fill: "#64748b" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "#64748b" }} axisLine={false} tickLine={false} />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="count" fill="#6366f1" radius={[3,3,0,0]} fillOpacity={0.8} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Listing count by city */}
            <div className="glass p-6">
              <h2 className="section-title mb-1">Listings by City</h2>
              <p className="text-xs text-slate-500 mb-4">Volume of scraped listings per market</p>
              <div className="space-y-2.5">
                {cityStats.slice(0, 6).map((c, i) => {
                  const max = cityStats[0]?.count || 1;
                  const pct = Math.round((c.count / max) * 100);
                  return (
                    <div key={c.city}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="text-slate-300 font-medium">{c.city}</span>
                        <span className="text-slate-500">{c.count} listings</span>
                      </div>
                      <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
                        <div className="h-full rounded-full transition-all duration-500"
                          style={{ width: `${pct}%`, background: GRADIENT_COLORS[i % GRADIENT_COLORS.length] }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Top investments */}
          {topInvestments.length > 0 && (
            <div className="glass p-6">
              <h2 className="section-title mb-4">🏆 Top Investment Opportunities</h2>
              <div className="overflow-x-auto">
                <table className="data-table w-full">
                  <thead>
                    <tr>
                      <th>Score</th>
                      <th>Property</th>
                      <th>City</th>
                      <th>Price</th>
                      <th>PLN/m²</th>
                      <th>Area</th>
                      <th>Rooms</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topInvestments.map((p) => (
                      <tr key={p.id}>
                        <td><ScoreBadge score={p.investment_score} size="sm" /></td>
                        <td>
                          <Link href={`/property/${p.id}`}
                            className="text-brand-400 hover:text-brand-300 font-medium transition-colors line-clamp-1 max-w-xs block">
                            {p.title}
                          </Link>
                        </td>
                        <td className="text-slate-300">{p.city}</td>
                        <td className="font-semibold text-white">{formatPrice(p.price)}</td>
                        <td className="text-brand-400">{formatPricePerSqm(p.price_per_sqm)}</td>
                        <td>{p.area} m²</td>
                        <td>{p.rooms}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </AppShell>
  );
}
