"use client";
import { useState } from "react";
import { Filter, X, ChevronDown } from "lucide-react";

const CITIES = ["Warszawa", "Kraków", "Wrocław", "Gdańsk", "Gdynia", "Sopot", "Poznań", "Łódź"];
const SOURCES = ["otodom", "olx"];
const TYPES = ["apartment", "house"];

function Select({ label, value, onChange, options }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-xs text-slate-500 font-medium">{label}</label>
      <select value={value} onChange={(e) => onChange(e.target.value)}
        className="input-dark text-sm appearance-none pr-8 bg-no-repeat"
        style={{ backgroundImage: "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'/%3E%3C/svg%3E\")", backgroundPosition: "right 8px center" }}>
        <option value="">All</option>
        {options.map((o) => (
          <option key={o} value={o}>{o}</option>
        ))}
      </select>
    </div>
  );
}

function RangeInputs({ label, minVal, maxVal, onMinChange, onMaxChange, placeholder }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-xs text-slate-500 font-medium">{label}</label>
      <div className="flex gap-2">
        <input type="number" value={minVal} onChange={(e) => onMinChange(e.target.value)}
          placeholder={`Min ${placeholder}`} className="input-dark text-sm w-full" />
        <input type="number" value={maxVal} onChange={(e) => onMaxChange(e.target.value)}
          placeholder={`Max ${placeholder}`} className="input-dark text-sm w-full" />
      </div>
    </div>
  );
}

export default function FilterPanel({ filters, onChange, onReset }) {
  const [open, setOpen] = useState(true);

  const set = (key) => (val) => onChange({ ...filters, [key]: val, page: 1 });

  const hasActive = Object.entries(filters).some(
    ([k, v]) => !["page", "page_size", "sort_by", "sort_order"].includes(k) && v !== "" && v != null
  );

  return (
    <div className="glass">
      <button onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-3 text-sm font-medium text-slate-200">
        <span className="flex items-center gap-2">
          <Filter size={14} className="text-brand-400" />
          Filters
          {hasActive && <span className="w-1.5 h-1.5 bg-brand-500 rounded-full" />}
        </span>
        <ChevronDown size={14} className={`text-slate-500 transition-transform ${open ? "rotate-180" : ""}`} />
      </button>

      {open && (
        <div className="px-4 pb-4 space-y-4 border-t border-slate-800/60 pt-4">
          <Select label="City" value={filters.city || ""} onChange={set("city")} options={CITIES} />
          <Select label="Source" value={filters.source || ""} onChange={set("source")} options={SOURCES} />
          <Select label="Type" value={filters.property_type || ""} onChange={set("property_type")} options={TYPES} />

          <RangeInputs label="Price (PLN)" minVal={filters.min_price || ""} maxVal={filters.max_price || ""}
            onMinChange={set("min_price")} onMaxChange={set("max_price")} placeholder="price" />

          <RangeInputs label="Area (m²)" minVal={filters.min_area || ""} maxVal={filters.max_area || ""}
            onMinChange={set("min_area")} onMaxChange={set("max_area")} placeholder="m²" />

          <div className="flex flex-col gap-1">
            <label className="text-xs text-slate-500 font-medium">Min AI Score</label>
            <input type="number" min="0" max="100"
              value={filters.min_investment_score || ""}
              onChange={(e) => set("min_investment_score")(e.target.value)}
              placeholder="e.g. 60" className="input-dark text-sm" />
          </div>

          <div className="space-y-2">
            {[
              { key: "anomaly_only", label: "Anomalies only", color: "text-yellow-400" },
              { key: "scam_alerts_only", label: "Scam alerts only", color: "text-red-400" },
            ].map(({ key, label, color }) => (
              <label key={key} className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={filters[key] || false}
                  onChange={(e) => set(key)(e.target.checked)}
                  className="rounded border-slate-700 bg-surface-900 accent-brand-500" />
                <span className={`text-xs ${color}`}>{label}</span>
              </label>
            ))}
          </div>

          {hasActive && (
            <button onClick={onReset}
              className="w-full flex items-center justify-center gap-2 text-xs text-slate-500 hover:text-slate-300 py-1.5 border border-slate-800 rounded-lg transition-colors">
              <X size={11} /> Reset filters
            </button>
          )}
        </div>
      )}
    </div>
  );
}
