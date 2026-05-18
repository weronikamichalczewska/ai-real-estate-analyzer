"use client";
import Link from "next/link";
import Image from "next/image";
import { MapPin, Maximize2, BedDouble, Calendar, AlertTriangle, Shield } from "lucide-react";
import ScoreBadge from "@/components/ai/ScoreBadge";
import { formatPrice, formatPricePerSqm, sourceColor, propertyTypeIcon, truncate } from "@/lib/utils";

export default function PropertyCard({ property: p }) {
  const hasImage = p.image_urls?.length > 0;
  const img = hasImage ? p.image_urls[0] : null;

  return (
    <Link href={`/property/${p.id}`} className="property-card block">
      {/* Image */}
      <div className="relative w-full h-44 bg-surface-850 overflow-hidden">
        {img ? (
          <img src={img} alt={p.title} className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105" />
        ) : (
          <div className="w-full h-full flex flex-col items-center justify-center gap-2 bg-surface-850">
            <span className="text-4xl">{propertyTypeIcon(p.property_type)}</span>
            <p className="text-xs text-slate-600">No image available</p>
          </div>
        )}
        {/* Overlay badges */}
        <div className="absolute top-2 left-2 flex gap-1.5">
          <span className={`badge ${sourceColor(p.source)}`}>{p.source}</span>
          {p.scam_flag && (
            <span className="badge bg-red-500/80 text-white border-red-600">
              <Shield size={9} /> Scam Risk
            </span>
          )}
          {p.anomaly_flag && !p.scam_flag && (
            <span className="badge bg-yellow-500/80 text-black border-yellow-600">
              <AlertTriangle size={9} /> Anomaly
            </span>
          )}
        </div>
        {/* Score */}
        <div className="absolute top-2 right-2">
          <ScoreBadge score={p.investment_score} size="sm" />
        </div>
      </div>

      {/* Body */}
      <div className="p-4 space-y-3">
        <div>
          <p className="text-sm font-semibold text-slate-100 leading-snug line-clamp-2 group-hover:text-white transition-colors">
            {p.title}
          </p>
          {(p.district || p.city) && (
            <div className="flex items-center gap-1 mt-1">
              <MapPin size={10} className="text-slate-600 shrink-0" />
              <p className="text-xs text-slate-500 truncate">
                {[p.district, p.city].filter(Boolean).join(", ")}
              </p>
            </div>
          )}
        </div>

        {/* Specs row */}
        <div className="flex items-center gap-3 text-xs text-slate-500">
          {p.area && (
            <span className="flex items-center gap-1">
              <Maximize2 size={10} /> {p.area} m²
            </span>
          )}
          {p.rooms && (
            <span className="flex items-center gap-1">
              <BedDouble size={10} /> {p.rooms} rooms
            </span>
          )}
          {p.year_built && (
            <span className="flex items-center gap-1">
              <Calendar size={10} /> {p.year_built}
            </span>
          )}
        </div>

        {/* Price */}
        <div className="flex items-end justify-between pt-1 border-t border-slate-800/60">
          <div>
            <p className="text-base font-bold text-white">{formatPrice(p.price)}</p>
            <p className="text-xs text-slate-500">{formatPricePerSqm(p.price_per_sqm)}</p>
          </div>
          {p.ai_tags?.length > 0 && (
            <span className="badge bg-brand-600/10 text-brand-300 border-brand-600/20 capitalize">
              {p.ai_tags[0].replace(/-/g, " ")}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}
