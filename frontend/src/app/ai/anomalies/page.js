"use client";
import { useState, useEffect } from "react";
import AppShell from "@/components/layout/AppShell";
import PropertyCard from "@/components/properties/PropertyCard";
import { api } from "@/lib/api";
import { AlertTriangle } from "lucide-react";

export default function AnomaliesPage() {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const data = await api.ai.anomalies(50);
        setProperties(data || []);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <AppShell title="Price Anomalies" subtitle="Listings significantly below or above market average">
      <div className="glass p-6 mb-6 border-yellow-500/30">
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-full bg-yellow-500/20 flex items-center justify-center shrink-0 border border-yellow-500/40">
            <AlertTriangle className="text-yellow-400" size={20} />
          </div>
          <div>
            <h2 className="text-lg font-bold text-white">Anomaly Detection</h2>
            <p className="text-sm text-slate-300 mt-1">
              These properties have been flagged by the AI because their price per square meter deviates significantly from the local market average (high z-score). 
              Negative z-scores indicate properties priced below market (potential deals), while positive z-scores indicate overpriced properties.
            </p>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="glass h-80 skeleton rounded-xl" />
          ))}
        </div>
      ) : properties.length === 0 ? (
        <div className="glass p-16 text-center">
          <p className="text-4xl mb-3">✅</p>
          <p className="text-slate-400">No anomalies detected</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {properties.map((p) => <PropertyCard key={p.id} property={p} />)}
        </div>
      )}
    </AppShell>
  );
}
