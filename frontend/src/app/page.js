"use client";
import { useState, useEffect } from "react";
import AppShell from "@/components/layout/AppShell";
import StatsCards from "@/components/dashboard/StatsCards";
import PriceChart from "@/components/dashboard/PriceChart";
import RecentListings from "@/components/dashboard/RecentListings";
import { api } from "@/lib/api";
import { RefreshCw, Zap } from "lucide-react";

export default function DashboardPage() {
  const [overview, setOverview] = useState(null);
  const [properties, setProperties] = useState([]);
  const [cityStats, setCityStats] = useState([]);
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);
  const [scraping, setScraping] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [ov, props, cities, tr] = await Promise.allSettled([
          api.analytics.overview(),
          api.properties.list({ page_size: 12, sort_by: "scraped_at", sort_order: "desc" }),
          api.analytics.cities(),
          api.analytics.trends(),
        ]);
        if (ov.status === "fulfilled") setOverview(ov.value);
        if (props.status === "fulfilled") setProperties(props.value.items || []);
        if (cities.status === "fulfilled") setCityStats(cities.value || []);
        if (tr.status === "fulfilled") setTrends(tr.value || []);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const handleScrape = async () => {
    setScraping(true);
    try {
      await api.properties.triggerScrape();
      setTimeout(() => window.location.reload(), 3000);
    } finally {
      setTimeout(() => setScraping(false), 3000);
    }
  };

  return (
    <AppShell title="Dashboard" subtitle="Market overview & AI insights">
      {/* Hero banner */}
      <div className="relative overflow-hidden rounded-xl p-6 mb-6 bg-gradient-brand">
        <div className="absolute inset-0 opacity-20"
          style={{ backgroundImage: "url(\"data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E\")" }}
        />
        <div className="relative flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-white">AI Real Estate Analyzer</h2>
            <p className="text-indigo-200 text-sm mt-1">
              Scraping • Anomaly Detection • Investment Scoring • Scam Alerts
            </p>
          </div>
          <button onClick={handleScrape} disabled={scraping}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-white/15 hover:bg-white/25 text-white text-sm font-medium transition-all border border-white/20 disabled:opacity-60">
            {scraping ? <RefreshCw size={14} className="animate-spin" /> : <Zap size={14} />}
            {scraping ? "Scraping…" : "Trigger Scrape"}
          </button>
        </div>
      </div>

      {/* KPI stats */}
      <div className="mb-6">
        <StatsCards overview={overview} />
      </div>

      {/* Chart + Recent */}
      <div className="grid grid-cols-1 xl:grid-cols-5 gap-6 mb-6">
        <div className="xl:col-span-3">
          <PriceChart trends={trends} cityStats={cityStats} />
        </div>
        <div className="xl:col-span-2">
          <RecentListings properties={properties} />
        </div>
      </div>

      {/* City stats table */}
      {cityStats.length > 0 && (
        <div className="glass p-6">
          <h2 className="section-title mb-4">Market by City</h2>
          <div className="overflow-x-auto">
            <table className="data-table w-full">
              <thead>
                <tr>
                  <th>City</th>
                  <th>Listings</th>
                  <th>Avg Price</th>
                  <th>Avg PLN/m²</th>
                  <th>Min Price</th>
                  <th>Max Price</th>
                </tr>
              </thead>
              <tbody>
                {cityStats.map((row) => (
                  <tr key={row.city}>
                    <td className="font-medium text-white">{row.city}</td>
                    <td>{row.count}</td>
                    <td>{row.avg_price?.toLocaleString("pl-PL")} PLN</td>
                    <td className="text-brand-400 font-medium">
                      {row.avg_price_per_sqm?.toLocaleString("pl-PL")} PLN/m²
                    </td>
                    <td className="text-green-400">{row.min_price?.toLocaleString("pl-PL")} PLN</td>
                    <td className="text-red-400">{row.max_price?.toLocaleString("pl-PL")} PLN</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </AppShell>
  );
}
