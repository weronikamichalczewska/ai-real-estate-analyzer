"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, Building2, BarChart3, Map,
  AlertTriangle, Shield, Zap, Github,
} from "lucide-react";

const NAV = [
  { href: "/",            label: "Dashboard",   icon: LayoutDashboard },
  { href: "/properties",  label: "Properties",  icon: Building2 },
  { href: "/analytics",   label: "Analytics",   icon: BarChart3 },
  { href: "/map",         label: "Map View",    icon: Map },
  { href: "/ai/anomalies",label: "Anomalies",   icon: AlertTriangle },
  { href: "/ai/scams",    label: "Scam Alerts", icon: Shield },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="fixed inset-y-0 left-0 z-40 w-60 flex flex-col"
      style={{ background: "rgba(8,13,26,0.95)", borderRight: "1px solid rgba(99,102,241,0.12)" }}>

      {/* Logo */}
      <div className="px-5 py-5 border-b border-slate-800/60">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-brand flex items-center justify-center shadow-glow-brand">
            <Zap size={16} className="text-white" />
          </div>
          <div>
            <p className="text-sm font-bold text-white leading-none">RE Analyzer</p>
            <p className="text-xs text-slate-500 mt-0.5">AI-Powered</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
        <p className="text-[10px] font-semibold uppercase tracking-widest text-slate-600 px-3 pb-2">
          Main
        </p>
        {NAV.map(({ href, label, icon: Icon }) => {
          const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
          return (
            <Link key={href} href={href}
              className={`nav-item ${active ? "active" : ""}`}>
              <Icon size={16} className={active ? "text-brand-400" : ""} />
              {label}
              {label === "Scam Alerts" && (
                <span className="ml-auto text-[10px] bg-red-500/20 text-red-400 border border-red-500/30 rounded-full px-1.5 py-0.5">
                  AI
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="px-4 py-4 border-t border-slate-800/60">
        <a href="https://github.com" target="_blank" rel="noopener"
          className="flex items-center gap-2 text-xs text-slate-500 hover:text-slate-300 transition-colors">
          <Github size={13} />
          View on GitHub
        </a>
        <p className="text-[10px] text-slate-700 mt-2">
          Demo mode • All data simulated
        </p>
      </div>
    </aside>
  );
}
