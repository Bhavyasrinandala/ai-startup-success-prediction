import React, { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Brain,
  Briefcase,
  Compass,
  DollarSign,
  FileDown,
  Grid,
  History,
  Home,
  Info,
  Menu,
  Moon,
  ShieldAlert,
  Sparkles,
  Sun,
  X,
} from "lucide-react";
import { HealthStatus } from "../types/startup";

interface LayoutProps {
  children: React.ReactNode;
  health: HealthStatus | null;
  darkMode: boolean;
  onToggleDarkMode: () => void;
}

const NAV_ITEMS = [
  { to: "/", label: "Home Dashboard", icon: Home },
  { to: "/analyze", label: "Analyze Startup", icon: Activity },
  { to: "/results", label: "Results Dashboard", icon: BarChart3 },
  { to: "/prediction", label: "Startup Success Prediction", icon: Brain },
  { to: "/market", label: "Market Validation", icon: Compass },
  { to: "/financials", label: "Financial Analysis", icon: DollarSign },
  { to: "/risks", label: "Risk Assessment", icon: ShieldAlert },
  { to: "/competitors", label: "Competitor Analysis", icon: Briefcase },
  { to: "/swot", label: "SWOT Analysis", icon: Grid },
  { to: "/recommendations", label: "AI Recommendations", icon: Sparkles },
  { to: "/history", label: "Analysis History", icon: History },
  { to: "/reports", label: "Download Reports", icon: FileDown },
  { to: "/about", label: "About Project", icon: Info },
];

export const Layout: React.FC<LayoutProps> = ({
  children,
  health,
  darkMode,
  onToggleDarkMode,
}) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  const sidebarContent = (
    <div className="flex h-full flex-col justify-between bg-navy-900 text-slate-100">
      <div>
        <div className="border-b border-navy-700 px-4 py-5">
          <p className="text-[11px] font-semibold uppercase tracking-widest text-blue-300">
            Startup Intelligence Suite
          </p>
          <h1 className="mt-1 text-sm font-extrabold leading-snug text-white">
            AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM
          </h1>
        </div>

        <nav className="space-y-1 px-3 py-4">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2 text-xs font-medium transition ${
                  isActive
                    ? "bg-blue-600 text-white shadow-sm"
                    : "text-slate-200 hover:bg-navy-800 hover:text-white"
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="border-t border-navy-700 p-4 text-xs">
        <div className="mb-2 flex items-center justify-between">
          <span className="font-semibold text-blue-200">System Health</span>
          <span
            className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
              health?.status === "ok"
                ? "bg-emerald-500/20 text-emerald-300"
                : "bg-rose-500/20 text-rose-300"
            }`}
          >
            {health?.status === "ok" ? "API Online" : "API Offline"}
          </span>
        </div>
        <div className="space-y-1 text-[11px] text-slate-300">
          <div>DB: {health ? `${health.database_backend} (${health.database_connected ? "OK" : "Down"})` : "Checking..."}</div>
          <div>ML: {health?.ml_model_ready ? "XGBoost Ready" : "Not Trained"}</div>
          <div>LLM: {health?.llm_configured ? health.llm_provider : "Unconfigured (Local Mode)"}</div>
        </div>
      </div>
    </div>
  );

  return (
    <div className={darkMode ? "dark" : ""}>
      <div className="flex min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
        {/* Desktop Sidebar */}
        <aside className="hidden w-64 shrink-0 lg:block">{sidebarContent}</aside>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <div className="w-64">{sidebarContent}</div>
            <div
              className="flex-1 bg-black/50"
              onClick={() => setMobileOpen(false)}
            />
          </div>
        )}

        {/* Main Content Area */}
        <div className="flex min-w-0 flex-1 flex-col">
          <header className="sticky top-0 z-30 border-b border-blue-100 bg-white/95 px-4 py-3 backdrop-blur dark:border-slate-800 dark:bg-navy-950/95 sm:px-6">
            <div className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={() => setMobileOpen(!mobileOpen)}
                  className="rounded-lg border border-slate-200 p-2 text-navy-900 lg:hidden dark:border-slate-700 dark:text-slate-100"
                  aria-label="Toggle Menu"
                >
                  {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
                </button>
                <div>
                  <h2 className="text-sm font-extrabold tracking-wide text-navy-900 sm:text-base dark:text-white">
                    AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    AI-Powered Business Intelligence, Startup Evaluation and Predictive Analytics Platform.
                  </p>
                </div>
              </div>

              <button
                type="button"
                onClick={onToggleDarkMode}
                className="inline-flex items-center gap-1.5 rounded-lg border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs font-semibold text-navy-900 hover:bg-blue-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
              >
                {darkMode ? <Sun className="h-3.5 w-3.5" /> : <Moon className="h-3.5 w-3.5" />}
                <span className="hidden sm:inline">{darkMode ? "Light" : "Dark"}</span>
              </button>
            </div>
          </header>

          <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6">{children}</main>
        </div>
      </div>
    </div>
  );
};
