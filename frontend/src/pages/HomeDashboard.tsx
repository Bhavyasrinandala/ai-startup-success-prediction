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
      {/* Overview Banner */}
      <section className="rounded-lg border border-navy-700 bg-navy-900 p-6 text-white">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">
              Evaluate your startup&apos;s potential.
            </h2>
            <p className="mt-1 text-sm text-slate-300">
              Predict outcome alignment, financial runway, and key business risks.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link
              to="/analyze"
              className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-500"
            >
              <span>New Evaluation</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            {latestResult && (
              <Link
                to="/results"
                className="inline-flex items-center gap-2 rounded-md border border-slate-500/60 bg-navy-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-navy-700"
              >
                <BarChart3 className="h-4 w-4" />
                <span>Latest Results</span>
              </Link>
            )}
          </div>
        </div>
      </section>

      {/* Summary Metrics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <Brain className="h-4 w-4 text-blue-600" />
            <span>Model Accuracy</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">
            {evalData ? `${(evalData.calibrated_best_metrics.roc_auc * 100).toFixed(1)}% AUC` : "—"}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {evalData ? `${evalData.rows_total.toLocaleString()} historical cases` : ""}
          </p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <Database className="h-4 w-4 text-blue-600" />
            <span>Saved Evaluations</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">
            {history.length}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {health?.database_connected ? "Connected" : "Unavailable"}
          </p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <ShieldCheck className="h-4 w-4 text-blue-600" />
            <span>Risk Dimensions</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">8 Factors</p>
          <p className="mt-1 text-xs text-slate-500">Scored 0–100</p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <FileText className="h-4 w-4 text-blue-600" />
            <span>Reports</span>
          </div>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">PDF Export</p>
          <p className="mt-1 text-xs text-slate-500">Available per evaluation</p>
        </div>
      </div>

      {/* Model Benchmark Chart */}
      {chartData.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-navy-900 dark:text-white">
              Prediction Model Benchmark
            </h3>
            <span className="rounded bg-blue-50 px-2.5 py-1 text-xs font-semibold text-blue-700 dark:bg-slate-800 dark:text-blue-300">
              Active: {evalData.best_model_name}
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
                <Bar dataKey="rocAuc" name="ROC-AUC (%)" fill="#0A192F" radius={[3, 3, 0, 0]} />
                <Bar dataKey="f1Score" name="F1-Score (%)" fill="#1D4ED8" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Recent Evaluations Preview */}
      {history.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-sm font-bold text-navy-900 dark:text-white">Recent Evaluations</h3>
            <Link to="/history" className="text-xs font-semibold text-blue-600 hover:underline dark:text-blue-400">
              View All ({history.length})
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-700">
                  <th className="py-2">Startup</th>
                  <th>Industry</th>
                  <th>Stage</th>
                  <th>ML Estimate</th>
                  <th>Readiness</th>
                  <th>Risk</th>
                </tr>
              </thead>
              <tbody>
                {history.slice(0, 5).map((item) => (
                  <tr key={item.analysis_id} className="border-b border-slate-100 last:border-0 dark:border-slate-800">
                    <td className="py-2 font-semibold text-navy-900 dark:text-white">{item.startup_name}</td>
                    <td className="text-slate-600 dark:text-slate-300">{item.industry}</td>
                    <td className="text-slate-600 dark:text-slate-300">{item.stage}</td>
                    <td className="font-medium text-slate-700 dark:text-slate-200">
                      {item.success_probability !== null ? `${item.success_probability.toFixed(1)}%` : "Insufficient"}
                    </td>
                    <td className="text-slate-600 dark:text-slate-300">{item.readiness_score}/100</td>
                    <td>
                      <span
                        className={`inline-block rounded px-2 py-0.5 text-[11px] font-semibold ${
                          item.overall_risk_level === "Low"
                            ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
                            : item.overall_risk_level === "Medium"
                            ? "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300"
                            : "bg-rose-50 text-rose-700 dark:bg-rose-950 dark:text-rose-300"
                        }`}
                      >
                        {item.overall_risk_level}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
