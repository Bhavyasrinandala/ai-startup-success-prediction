import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, BarChart3, Brain, Database, FileText, ShieldCheck } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { fetchMlEvaluation } from "../services/api";
import { HealthStatus, HistoryItem, ValidationResult } from "../types/startup";

interface HomeDashboardProps {
  health: HealthStatus | null;
  latestResult: ValidationResult | null;
  history: HistoryItem[];
}

export const HomeDashboard: React.FC<HomeDashboardProps> = ({
  health,
  latestResult,
  history,
}) => {
  const [mlEval, setMlEval] = useState<any>(null);

  useEffect(() => {
    fetchMlEvaluation().then(setMlEval).catch(() => setMlEval(null));
  }, []);

  const evalData = mlEval?.evaluation;
  const chartData = evalData?.models_comparison
    ? Object.entries(evalData.models_comparison).map(([name, m]: [string, any]) => ({
        name: name.replace(" Regression", " Reg.").replace(" Boosting", " Boost"),
        rocAuc: Number((m.roc_auc * 100).toFixed(1)),
        f1Score: Number((m.f1_score * 100).toFixed(1)),
      }))
    : [];

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <section className="rounded-2xl bg-gradient-to-r from-navy-900 via-navy-800 to-blue-700 p-6 text-white shadow-md sm:p-8">
        <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
          <div className="max-w-2xl">
            <span className="inline-block rounded-full bg-blue-500/30 px-3 py-1 text-xs font-semibold text-blue-100">
              Data-Driven Venture Diligence Platform
            </span>
            <h2 className="mt-3 text-2xl font-extrabold tracking-tight sm:text-3xl">
              Evaluate Startup Viability With Calibrated ML & Structured Risk Intelligence
            </h2>
            <p className="mt-2 text-sm text-blue-100">
              Submit your startup profile across 6 structured dimensions to run historical Crunchbase ML
              prediction (with SHAP explainability), financial feasibility math, 8-factor risk scoring,
              SWOT diagnostics, and branded PDF report export.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link
              to="/analyze"
              className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-navy-900 shadow hover:bg-blue-50"
            >
              <span>ANALYZE MY STARTUP</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            {latestResult && (
              <Link
                to="/results"
                className="inline-flex items-center gap-2 rounded-xl border border-blue-300/40 bg-navy-900/40 px-4 py-3 text-sm font-semibold text-white hover:bg-navy-900/60"
              >
                <BarChart3 className="h-4 w-4" />
                <span>View Latest Results</span>
              </Link>
            )}
          </div>
        </div>
      </section>

      {/* Platform KPI Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-blue-100 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-bold uppercase text-slate-500">
            <Brain className="h-4 w-4 text-blue-600" />
            <span>Active ML Model</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">
            {evalData ? `${evalData.best_model_name} (Calibrated)` : "Loading..."}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {evalData
              ? `ROC-AUC ${(evalData.calibrated_best_metrics.roc_auc * 100).toFixed(1)}% | ${evalData.rows_total.toLocaleString()} labeled startups`
              : "5 algorithms compared"}
          </p>
        </div>

        <div className="rounded-xl border border-blue-100 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-bold uppercase text-slate-500">
            <Database className="h-4 w-4 text-blue-600" />
            <span>Persistence Engine</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">
            {health ? health.database_backend : "Checking..."}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {history.length} saved evaluation(s) in history
          </p>
        </div>

        <div className="rounded-xl border border-blue-100 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-bold uppercase text-slate-500">
            <ShieldCheck className="h-4 w-4 text-blue-600" />
            <span>Validation Modules</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">8 Integrated Engines</p>
          <p className="mt-1 text-xs text-slate-500">
            ML + SHAP, Market, Financials, Risks, Competitor, SWOT, AI & PDF
          </p>
        </div>

        <div className="rounded-xl border border-blue-100 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-bold uppercase text-slate-500">
            <FileText className="h-4 w-4 text-blue-600" />
            <span>PDF Reporting</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">ReportLab Ready</p>
          <p className="mt-1 text-xs text-slate-500">
            Branded multi-section export with embedded risk chart
          </p>
        </div>
      </div>

      {/* Real Model Benchmark Chart */}
      {chartData.length > 0 && (
        <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-bold text-navy-900 dark:text-white">
                Trained Machine Learning Benchmark (Holdout Validation)
              </h3>
              <p className="text-xs text-slate-500">
                Real metrics evaluated on 1,259 holdout startups (49,436 cleaned records; 6,295 documented acquired vs. closed outcomes).
              </p>
            </div>
            <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
              Best: {evalData.best_model_name}
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                <Tooltip formatter={(val: number) => `${val}%`} />
                <Legend />
                <Bar dataKey="rocAuc" name="ROC-AUC (%)" fill="#0A192F" radius={[4, 4, 0, 0]} />
                <Bar dataKey="f1Score" name="F1-Score (%)" fill="#1D4ED8" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};
