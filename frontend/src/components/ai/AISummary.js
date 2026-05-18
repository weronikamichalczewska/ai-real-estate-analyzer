"use client";
import { Sparkles, AlertTriangle, Shield } from "lucide-react";

export default function AISummary({ summary, tags = [], scamFlag, anomalyFlag }) {
  if (!summary) {
    return (
      <div className="glass p-5 space-y-2">
        <div className="skeleton h-4 w-2/3 rounded" />
        <div className="skeleton h-3 w-full rounded" />
        <div className="skeleton h-3 w-5/6 rounded" />
      </div>
    );
  }

  return (
    <div className={`glass p-5 ${scamFlag ? "border-red-500/30" : anomalyFlag ? "border-yellow-500/30" : ""}`}>
      <div className="flex items-center gap-2 mb-3">
        <div className="w-7 h-7 rounded-lg bg-brand-600/20 border border-brand-600/30 flex items-center justify-center">
          <Sparkles size={13} className="text-brand-400" />
        </div>
        <span className="text-sm font-semibold text-slate-200">AI Analysis</span>
        {scamFlag && (
          <span className="badge bg-red-500/15 text-red-400 border-red-500/30 ml-auto">
            <Shield size={10} /> Scam Risk
          </span>
        )}
        {anomalyFlag && !scamFlag && (
          <span className="badge bg-yellow-500/15 text-yellow-400 border-yellow-500/30 ml-auto">
            <AlertTriangle size={10} /> Price Anomaly
          </span>
        )}
      </div>
      <p className="text-sm text-slate-300 leading-relaxed"
        dangerouslySetInnerHTML={{
          __html: summary
            .replace(/\*\*(.*?)\*\*/g, '<strong class="text-white">$1</strong>')
            .replace(/⚠️/g, '<span class="text-red-400">⚠️</span>')
            .replace(/🏆/g, '<span class="text-yellow-400">🏆</span>')
            .replace(/✅/g, '<span class="text-green-400">✅</span>')
            .replace(/📊/g, '<span class="text-brand-400">📊</span>')
            .replace(/📉/g, '<span class="text-red-400">📉</span>'),
        }}
      />
      {tags.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mt-3">
          {tags.map((tag) => (
            <span key={tag}
              className="badge bg-brand-600/10 text-brand-300 border-brand-600/20 capitalize">
              {tag.replace(/-/g, " ")}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
