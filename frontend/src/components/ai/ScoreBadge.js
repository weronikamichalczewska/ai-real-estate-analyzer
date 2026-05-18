"use client";
import { scoreColor, scoreLabel, scoreRingColor } from "@/lib/utils";

export default function ScoreBadge({ score, size = "md" }) {
  const pct = score != null ? Math.round(score) : null;
  const color = scoreRingColor(score);
  const label = scoreLabel(score);
  const textColor = scoreColor(score);

  if (size === "sm") {
    return (
      <div className="relative w-10 h-10 shrink-0">
        <svg viewBox="0 0 36 36" className="w-full h-full -rotate-90">
          <circle cx="18" cy="18" r="15" fill="none" stroke="#1e293b" strokeWidth="3" />
          {pct != null && (
            <circle cx="18" cy="18" r="15" fill="none" stroke={color} strokeWidth="3"
              strokeDasharray={`${(pct / 100) * 94.2} 94.2`}
              strokeLinecap="round" />
          )}
        </svg>
        <span className={`absolute inset-0 flex items-center justify-center text-[10px] font-bold ${textColor}`}>
          {pct ?? "?"}
        </span>
      </div>
    );
  }

  // size === "md" or "lg"
  const dim = size === "lg" ? "w-20 h-20" : "w-16 h-16";
  const textSize = size === "lg" ? "text-xl" : "text-base";

  return (
    <div className={`relative ${dim} shrink-0`}>
      <svg viewBox="0 0 36 36" className="w-full h-full -rotate-90">
        <circle cx="18" cy="18" r="15" fill="none" stroke="#1e293b" strokeWidth="2.5" />
        {pct != null && (
          <circle cx="18" cy="18" r="15" fill="none" stroke={color} strokeWidth="2.5"
            strokeDasharray={`${(pct / 100) * 94.2} 94.2`}
            strokeLinecap="round"
            style={{ filter: `drop-shadow(0 0 6px ${color}60)` }} />
        )}
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className={`font-bold ${textColor} ${textSize} leading-none`}>{pct ?? "?"}</span>
        <span className="text-[9px] text-slate-500 mt-0.5">{label}</span>
      </div>
    </div>
  );
}
