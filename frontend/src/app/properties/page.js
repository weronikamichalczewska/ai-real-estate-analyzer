"use client";
import { useState, useEffect, useCallback } from "react";
import { useSearchParams } from "next/navigation";
import AppShell from "@/components/layout/AppShell";
import PropertyCard from "@/components/properties/PropertyCard";
import FilterPanel from "@/components/properties/FilterPanel";
import { api } from "@/lib/api";
import { Search, ChevronLeft, ChevronRight, SlidersHorizontal } from "lucide-react";

const DEFAULT_FILTERS = {
  city: "", source: "", property_type: "",
  min_price: "", max_price: "", min_area: "", max_area: "",
  min_rooms: "", max_rooms: "", min_investment_score: "",
  anomaly_only: false, scam_alerts_only: false,
  sort_by: "scraped_at", sort_order: "desc",
  page: 1, page_size: 20,
};

function cleanFilters(f) {
  return Object.fromEntries(
    Object.entries(f).filter(([, v]) => v !== "" && v !== false && v != null)
  );
}

export default function PropertiesPage() {
  const searchParams = useSearchParams();
  const queryQ = searchParams.get("q") || "";

  const [filters, setFilters] = useState({ ...DEFAULT_FILTERS });
  const [results, setResults] = useState([]);
  const [searchResults, setSearchResults] = useState([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState(queryQ);
  const [isSearchMode, setIsSearchMode] = useState(!!queryQ);
  const [showFilters, setShowFilters] = useState(true);

  const loadProperties = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.properties.list(cleanFilters(filters));
      setResults(data.items || []);
      setTotal(data.total || 0);
      setPages(data.pages || 1);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  const handleSearch = useCallback(async (q) => {
    if (!q.trim()) { setIsSearchMode(false); return; }
    setLoading(true);
    setIsSearchMode(true);
    try {
      const data = await api.properties.search(q, { city: filters.city, top_k: 20 });
      setSearchResults(data || []);
    } finally {
      setLoading(false);
    }
  }, [filters.city]);

  useEffect(() => {
    if (!isSearchMode) loadProperties();
  }, [filters, isSearchMode, loadProperties]);

  useEffect(() => {
    if (queryQ) handleSearch(queryQ);
  }, [queryQ]);

  const items = isSearchMode ? searchResults.map((r) => r.property) : results;

  return (
    <AppShell title="Properties" subtitle={`${total.toLocaleString()} listings in database`}>
      <div className="flex gap-6">
        {/* Sidebar filters */}
        {showFilters && (
          <div className="w-64 shrink-0 space-y-4">
            <FilterPanel
              filters={filters}
              onChange={setFilters}
              onReset={() => setFilters(DEFAULT_FILTERS)}
            />
          </div>
        )}

        {/* Main */}
        <div className="flex-1 min-w-0 space-y-4">
          {/* Search bar */}
          <div className="glass p-3 flex gap-3">
            <button onClick={() => setShowFilters(!showFilters)}
              className="btn-ghost h-9 px-3 shrink-0">
              <SlidersHorizontal size={14} />
            </button>
            <form className="flex-1 relative" onSubmit={(e) => { e.preventDefault(); handleSearch(searchQuery); }}>
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
              <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Semantic search: 'quiet apartment near metro with balcony'…"
                className="input-dark pl-9 h-9" />
            </form>
            <button type="submit" onClick={() => handleSearch(searchQuery)} className="btn-primary h-9 shrink-0">
              Search
            </button>
            {isSearchMode && (
              <button onClick={() => { setIsSearchMode(false); setSearchQuery(""); }}
                className="btn-ghost h-9 px-3 shrink-0 text-xs">
                Clear
              </button>
            )}

            {/* Sort */}
            {!isSearchMode && (
              <select value={`${filters.sort_by}:${filters.sort_order}`}
                onChange={(e) => {
                  const [sort_by, sort_order] = e.target.value.split(":");
                  setFilters(f => ({ ...f, sort_by, sort_order, page: 1 }));
                }}
                className="input-dark h-9 text-xs w-44 shrink-0">
                <option value="scraped_at:desc">Newest first</option>
                <option value="price:asc">Price: Low→High</option>
                <option value="price:desc">Price: High→Low</option>
                <option value="investment_score:desc">Best Score</option>
                <option value="price_per_sqm:asc">Cheapest per m²</option>
              </select>
            )}
          </div>

          {/* Results count */}
          <div className="flex items-center justify-between text-xs text-slate-500 px-1">
            <span>
              {isSearchMode
                ? `${items.length} semantic matches`
                : `${total.toLocaleString()} properties found`}
            </span>
            {!isSearchMode && pages > 1 && (
              <span>Page {filters.page} of {pages}</span>
            )}
          </div>

          {/* Grid */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="glass h-80 skeleton rounded-xl" />
              ))}
            </div>
          ) : items.length === 0 ? (
            <div className="glass p-16 text-center">
              <p className="text-4xl mb-3">🏘️</p>
              <p className="text-slate-400">No properties found</p>
              <p className="text-xs text-slate-600 mt-1">Try adjusting your filters or trigger a scrape from the dashboard</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {items.map((p) => <PropertyCard key={p.id} property={p} />)}
            </div>
          )}

          {/* Pagination */}
          {!isSearchMode && pages > 1 && (
            <div className="flex items-center justify-center gap-2 pt-4">
              <button disabled={filters.page <= 1}
                onClick={() => setFilters(f => ({ ...f, page: f.page - 1 }))}
                className="btn-ghost h-9 px-3 disabled:opacity-40">
                <ChevronLeft size={14} />
              </button>
              {Array.from({ length: Math.min(pages, 7) }, (_, i) => i + 1).map((pg) => (
                <button key={pg} onClick={() => setFilters(f => ({ ...f, page: pg }))}
                  className={`h-9 w-9 rounded-lg text-sm font-medium transition-colors ${
                    filters.page === pg
                      ? "bg-brand-600 text-white"
                      : "btn-ghost"
                  }`}>
                  {pg}
                </button>
              ))}
              <button disabled={filters.page >= pages}
                onClick={() => setFilters(f => ({ ...f, page: f.page + 1 }))}
                className="btn-ghost h-9 px-3 disabled:opacity-40">
                <ChevronRight size={14} />
              </button>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
