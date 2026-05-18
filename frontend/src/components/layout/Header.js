"use client";
import { useState } from "react";
import { Search, RefreshCw, Bell } from "lucide-react";
import { useRouter } from "next/navigation";

export default function Header({ title, subtitle }) {
  const [query, setQuery] = useState("");
  const router = useRouter();

  const handleSearch = (e) => {
    e.preventDefault();
    if (query.trim()) {
      router.push(`/properties?q=${encodeURIComponent(query.trim())}`);
    }
  };

  return (
    <header className="flex items-center justify-between px-6 py-4 border-b border-slate-800/60"
      style={{ background: "rgba(8,13,26,0.8)", backdropFilter: "blur(12px)" }}>

      {/* Title */}
      <div>
        <h1 className="text-lg font-semibold text-white leading-tight">{title}</h1>
        {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
      </div>

      {/* Search */}
      <form onSubmit={handleSearch} className="flex-1 max-w-sm mx-6">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Semantic search properties…"
            className="input-dark pl-9 pr-4 h-9"
          />
        </div>
      </form>

      {/* Actions */}
      <div className="flex items-center gap-3">
        <button className="btn-ghost h-9 px-3"
          title="Refresh data"
          onClick={() => window.location.reload()}>
          <RefreshCw size={14} />
        </button>
        <button className="relative btn-ghost h-9 px-3">
          <Bell size={14} />
          <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-accent-red rounded-full" />
        </button>
        <div className="w-8 h-8 rounded-full bg-gradient-brand flex items-center justify-center text-xs font-bold text-white shadow-glow-brand">
          AI
        </div>
      </div>
    </header>
  );
}
