"use client";
import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import AppShell from "@/components/layout/AppShell";
import ScoreBadge from "@/components/ai/ScoreBadge";
import AISummary from "@/components/ai/AISummary";
import { api } from "@/lib/api";
import { formatPrice, formatPricePerSqm, formatDate, sourceColor, propertyTypeIcon } from "@/lib/utils";
import { MapPin, Maximize2, BedDouble, Calendar, Layers, ExternalLink, ArrowLeft, Shield, AlertTriangle } from "lucide-react";

function InfoRow({ icon: Icon, label, value }) {
  if (!value) return null;
  return (
    <div className="flex items-center gap-3 py-2 border-b border-slate-800/40 last:border-0">
      <Icon size={13} className="text-slate-600 shrink-0" />
      <span className="text-xs text-slate-500 w-28 shrink-0">{label}</span>
      <span className="text-sm text-slate-200 font-medium">{value}</span>
    </div>
  );
}

export default function PropertyDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const [property, setProperty] = useState(null);
  const [aiData, setAiData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedImg, setSelectedImg] = useState(0);

  useEffect(() => {
    async function load() {
      try {
        const [prop, ai] = await Promise.allSettled([
          api.properties.get(id),
          api.ai.score(id),
        ]);
        if (prop.status === "fulfilled") setProperty(prop.value);
        if (ai.status === "fulfilled") setAiData(ai.value);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  if (loading) {
    return (
      <AppShell title="Property Detail" subtitle="Loading…">
        <div className="space-y-4">
          <div className="skeleton h-80 rounded-xl" />
          <div className="grid grid-cols-3 gap-4">
            {[1,2,3].map(i => <div key={i} className="skeleton h-32 rounded-xl" />)}
          </div>
        </div>
      </AppShell>
    );
  }

  if (!property) {
    return (
      <AppShell title="Not Found">
        <div className="glass p-16 text-center">
          <p className="text-4xl mb-3">🏗️</p>
          <p className="text-slate-400">Property not found</p>
          <button onClick={() => router.push("/properties")} className="btn-ghost mt-4">
            <ArrowLeft size={14} /> Back to listings
          </button>
        </div>
      </AppShell>
    );
  }

  const p = property;
  const images = p.image_urls || [];

  return (
    <AppShell title={p.title} subtitle={[p.district, p.city].filter(Boolean).join(", ")}>
      <button onClick={() => router.back()} className="btn-ghost mb-4 text-xs">
        <ArrowLeft size={13} /> Back
      </button>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Left column — images + info */}
        <div className="xl:col-span-2 space-y-4">
          {/* Images */}
          <div className="glass overflow-hidden rounded-xl">
            <div className="w-full h-72 bg-surface-850">
              {images[selectedImg] ? (
                <img src={images[selectedImg]} alt={p.title}
                  className="w-full h-full object-cover" />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-6xl">
                  {propertyTypeIcon(p.property_type)}
                </div>
              )}
            </div>
            {images.length > 1 && (
              <div className="flex gap-2 p-3 overflow-x-auto">
                {images.map((img, i) => (
                  <button key={i} onClick={() => setSelectedImg(i)}
                    className={`shrink-0 w-16 h-12 rounded-lg overflow-hidden border-2 transition-all ${
                      i === selectedImg ? "border-brand-500" : "border-transparent"
                    }`}>
                    <img src={img} alt="" className="w-full h-full object-cover" />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Header */}
          <div className="glass p-5">
            <div className="flex items-start gap-4">
              <ScoreBadge score={p.investment_score} size="lg" />
              <div className="flex-1">
                <h1 className="text-lg font-bold text-white leading-snug">{p.title}</h1>
                <div className="flex items-center gap-2 mt-1">
                  <MapPin size={12} className="text-slate-500" />
                  <span className="text-sm text-slate-400">
                    {[p.address, p.district, p.city].filter(Boolean).join(", ")}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-2 mt-3">
                  <span className={`badge ${sourceColor(p.source)}`}>{p.source}</span>
                  {p.property_type && (
                    <span className="badge bg-slate-700/50 text-slate-300 border-slate-600">
                      {propertyTypeIcon(p.property_type)} {p.property_type}
                    </span>
                  )}
                  {p.scam_flag && (
                    <span className="badge bg-red-500/20 text-red-400 border-red-500/30">
                      <Shield size={10} /> Scam Risk
                    </span>
                  )}
                  {p.anomaly_flag && !p.scam_flag && (
                    <span className="badge bg-yellow-500/20 text-yellow-400 border-yellow-500/30">
                      <AlertTriangle size={10} /> Price Anomaly (z={p.anomaly_z_score?.toFixed(2)})
                    </span>
                  )}
                </div>
              </div>
              <div className="text-right shrink-0">
                <p className="text-2xl font-bold text-white">{formatPrice(p.price)}</p>
                <p className="text-sm text-slate-400">{formatPricePerSqm(p.price_per_sqm)}</p>
              </div>
            </div>
          </div>

          {/* AI Summary */}
          <AISummary
            summary={p.ai_summary}
            tags={p.ai_tags}
            scamFlag={p.scam_flag}
            anomalyFlag={p.anomaly_flag}
          />

          {/* Description */}
          {p.description && (
            <div className="glass p-5">
              <h2 className="section-title mb-3">Description</h2>
              <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">{p.description}</p>
            </div>
          )}
        </div>

        {/* Right column — specs + map */}
        <div className="space-y-4">
          {/* Specs */}
          <div className="glass p-5">
            <h2 className="section-title mb-3">Property Details</h2>
            <InfoRow icon={Maximize2}   label="Area"         value={p.area ? `${p.area} m²` : null} />
            <InfoRow icon={BedDouble}   label="Rooms"        value={p.rooms} />
            <InfoRow icon={Layers}      label="Floor"        value={p.floor != null ? `${p.floor} / ${p.total_floors || "?"}` : null} />
            <InfoRow icon={Calendar}    label="Year Built"   value={p.year_built} />
            <InfoRow icon={MapPin}      label="City"         value={p.city} />
            <InfoRow icon={MapPin}      label="District"     value={p.district} />
          </div>

          {/* Price breakdown */}
          <div className="glass p-5">
            <h2 className="section-title mb-3">Price Analysis</h2>
            <div className="space-y-2">
              {[
                { label: "Listed Price", value: formatPrice(p.price), color: "text-white" },
                { label: "Price per m²", value: formatPricePerSqm(p.price_per_sqm), color: "text-brand-400" },
                { label: "Scam Score", value: `${Math.round((p.scam_score || 0) * 100)}%`, color: p.scam_flag ? "text-red-400" : "text-green-400" },
              ].map(({ label, value, color }) => (
                <div key={label} className="flex justify-between text-sm py-1 border-b border-slate-800/40 last:border-0">
                  <span className="text-slate-500">{label}</span>
                  <span className={`font-semibold ${color}`}>{value}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Map placeholder */}
          {p.latitude && p.longitude && (
            <div className="glass p-5">
              <h2 className="section-title mb-3">Location</h2>
              <div className="w-full h-40 bg-surface-850 rounded-lg flex items-center justify-center text-slate-600 text-sm">
                📍 {p.latitude?.toFixed(4)}, {p.longitude?.toFixed(4)}
                <br />
                <span className="text-xs mt-1">(Open map view for heatmap)</span>
              </div>
            </div>
          )}

          {/* External link */}
          {p.url && (
            <a href={p.url} target="_blank" rel="noopener noreferrer"
              className="btn-primary w-full justify-center">
              <ExternalLink size={14} /> View Original Listing
            </a>
          )}

          {/* Metadata */}
          <div className="glass p-4 text-xs text-slate-600 space-y-1">
            <p>Scraped: {formatDate(p.scraped_at)}</p>
            <p>Analyzed: {formatDate(p.analyzed_at)}</p>
            <p className="font-mono break-all">ID: {p.id}</p>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
