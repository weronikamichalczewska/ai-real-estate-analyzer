"use client";
import { useState, useEffect } from "react";
import AppShell from "@/components/layout/AppShell";
import PropertyCard from "@/components/properties/PropertyCard";
import { api } from "@/lib/api";
import { Shield } from "lucide-react";

export default function ScamsPage() {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const data = await api.ai.scamAlerts(50);
        setProperties(data || []);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <AppShell title="Scam Alerts" subtitle="Listings flagged for suspicious patterns">
      <div className="glass p-6 mb-6 border-red-500/30">
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-full bg-red-500/20 flex items-center justify-center shrink-0 border border-red-500/40">
            <Shield className="text-red-400" size={20} />
          </div>
          <div>
            <h2 className="text-lg font-bold text-white">Scam Detection System</h2>
            <p className="text-sm text-slate-300 mt-1">
              The AI analyzes listings for common scam indicators: prices that are suspiciously low, suspicious keywords, 
              excessive punctuation, missing images, and other risky patterns. Exercise extreme caution when dealing with these listings.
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
          <p className="text-slate-400">No scam alerts found</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {properties.map((p) => <PropertyCard key={p.id} property={p} />)}
        </div>
      )}
    </AppShell>
  );
}
