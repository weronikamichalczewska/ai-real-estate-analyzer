"use client";
import { useState, useEffect, useRef } from "react";
import AppShell from "@/components/layout/AppShell";
import { api } from "@/lib/api";
import { formatPrice, formatPricePerSqm } from "@/lib/utils";

export default function MapPage() {
  const mapRef = useRef(null);
  const leafletRef = useRef(null);
  const [heatmapData, setHeatmapData] = useState([]);
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const [heat, props] = await Promise.allSettled([
        api.analytics.heatmap(),
        api.properties.list({ page_size: 100 }),
      ]);
      if (heat.status === "fulfilled") setHeatmapData(heat.value || []);
      if (props.status === "fulfilled") setProperties(props.value.items || []);
      setLoading(false);
    }
    load();
  }, []);

  useEffect(() => {
    if (loading || !mapRef.current || leafletRef.current) return;

    // Dynamically import Leaflet (SSR-safe)
    import("leaflet").then((L) => {
      const map = L.map(mapRef.current).setView([52.0, 19.5], 6);
      leafletRef.current = map;

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "© OpenStreetMap contributors",
        opacity: 0.6,
      }).addTo(map);

      // Add property markers
      properties.forEach((p) => {
        if (!p.latitude || !p.longitude) return;
        const color = p.investment_score >= 75 ? "#10b981" : p.investment_score >= 50 ? "#f59e0b" : "#6366f1";

        const icon = L.divIcon({
          html: `<div style="
            width:28px;height:28px;border-radius:50%;
            background:${color};border:2px solid rgba(255,255,255,0.3);
            display:flex;align-items:center;justify-content:center;
            font-size:9px;font-weight:700;color:white;
            box-shadow:0 0 10px ${color}60;
          ">${Math.round(p.investment_score || 0)}</div>`,
          className: "",
          iconSize: [28, 28],
          iconAnchor: [14, 14],
        });

        L.marker([p.latitude, p.longitude], { icon })
          .addTo(map)
          .bindPopup(`
            <div style="font-family:Inter,sans-serif;min-width:180px">
              <p style="font-weight:600;font-size:13px;margin-bottom:4px;color:#e2e8f0">${p.title?.slice(0, 50)}…</p>
              <p style="color:#94a3b8;font-size:11px">${[p.district, p.city].filter(Boolean).join(", ")}</p>
              <div style="margin-top:8px;display:flex;justify-content:space-between">
                <span style="font-weight:700;color:white;font-size:14px">${p.price ? p.price.toLocaleString("pl-PL") + " PLN" : "—"}</span>
                <span style="color:#818cf8;font-size:11px">${p.price_per_sqm ? Math.round(p.price_per_sqm) + " PLN/m²" : ""}</span>
              </div>
              <a href="/property/${p.id}" style="display:block;margin-top:8px;font-size:11px;color:#6366f1;text-decoration:none;">View details →</a>
            </div>
          `);
      });
    });

    return () => {
      if (leafletRef.current) {
        leafletRef.current.remove();
        leafletRef.current = null;
      }
    };
  }, [loading, properties]);

  return (
    <AppShell title="Map View" subtitle="Property heatmap & location explorer">
      <div className="space-y-4">
        {/* Legend */}
        <div className="glass p-4 flex flex-wrap items-center gap-6 text-xs text-slate-400">
          <span className="font-medium text-slate-300">Score Legend:</span>
          {[
            { color: "#10b981", label: "75–100 Excellent" },
            { color: "#f59e0b", label: "50–74 Good" },
            { color: "#6366f1", label: "0–49 Average" },
          ].map(({ color, label }) => (
            <span key={label} className="flex items-center gap-2">
              <span className="w-4 h-4 rounded-full" style={{ background: color, boxShadow: `0 0 8px ${color}60` }} />
              {label}
            </span>
          ))}
          <span className="ml-auto text-slate-600">
            {properties.length} markers loaded
          </span>
        </div>

        {/* Map */}
        <div className="glass overflow-hidden" style={{ height: "600px" }}>
          {loading ? (
            <div className="w-full h-full skeleton" />
          ) : (
            <div ref={mapRef} className="w-full h-full" />
          )}
        </div>

        {/* Stats below map */}
        {heatmapData.length > 0 && (
          <div className="glass p-4">
            <h2 className="section-title mb-3">Heatmap Data Points</h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
              {heatmapData.slice(0, 8).map((pt, i) => (
                <div key={i} className="bg-surface-850 rounded-lg p-3 text-xs space-y-1">
                  <p className="font-medium text-slate-300">{pt.city || "—"}</p>
                  <p className="text-brand-400 font-semibold">{Math.round(pt.price_per_sqm)} PLN/m²</p>
                  <p className="text-slate-600">{pt.lat?.toFixed(3)}, {pt.lng?.toFixed(3)}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
