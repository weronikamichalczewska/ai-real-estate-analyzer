"use client";
import Link from "next/link";
import { formatPrice, formatPricePerSqm, scoreColor, scoreLabel, sourceColor, truncate } from "@/lib/utils";
import { MapPin, ArrowRight } from "lucide-react";
import ScoreBadge from "@/components/ai/ScoreBadge";

export default function RecentListings({ properties = [] }) {
  if (!properties.length) {
    return (
      <div className="glass p-6">
        <h2 className="section-title mb-4">Recent Listings</h2>
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="skeleton h-16 rounded-lg" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="glass p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="section-title">Recent Listings</h2>
        <Link href="/properties" className="text-xs text-brand-400 hover:text-brand-300 flex items-center gap-1">
          View all <ArrowRight size={12} />
        </Link>
      </div>
      <div className="space-y-2">
        {properties.slice(0, 6).map((p) => (
          <Link key={p.id} href={`/property/${p.id}`}
            className="flex items-center gap-3 p-3 rounded-lg hover:bg-surface-850/60 transition-colors group">
            {/* Score ring */}
            <ScoreBadge score={p.investment_score} size="sm" />

            {/* Info */}
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-200 truncate group-hover:text-white transition-colors">
                {truncate(p.title, 55)}
              </p>
              <div className="flex items-center gap-2 mt-0.5">
                <MapPin size={10} className="text-slate-600 shrink-0" />
                <p className="text-xs text-slate-500 truncate">
                  {[p.district, p.city].filter(Boolean).join(", ")}
                </p>
              </div>
            </div>

            {/* Price */}
            <div className="text-right shrink-0">
              <p className="text-sm font-semibold text-white">{formatPrice(p.price)}</p>
              <p className="text-xs text-slate-500">{formatPricePerSqm(p.price_per_sqm)}</p>
            </div>

            {/* Source */}
            <span className={`badge ${sourceColor(p.source)} hidden sm:inline-flex shrink-0`}>
              {p.source}
            </span>
          </Link>
        ))}
      </div>
    </div>
  );
}
