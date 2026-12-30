import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, FileDown, Search, Trash2 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { deleteAnalysis, fetchAnalysisDetail, getPdfDownloadUrl } from "../services/api";
import { HistoryItem, ValidationResult } from "../types/startup";

const EmptyState: React.FC = () => (
  <div className="rounded-lg border border-slate-200 bg-white p-8 text-center dark:border-slate-800 dark:bg-slate-900">
    <h3 className="text-base font-bold text-navy-900 dark:text-white">No Evaluation Loaded</h3>
    <p className="mt-1 text-xs text-slate-500">
      Start a new evaluation or open one from History.
    </p>
    <Link to="/analyze" className="mt-4 inline-block rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white">
      New Evaluation
    </Link>
  </div>
);

export const PredictionPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const pred = result.prediction;
  const rows = Object.entries(pred.models_comparison || {});

  return (
    <div className="space-y-6">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-bold text-navy-900 dark:text-white">Startup Success Prediction</h2>
        <p className="mt-1 text-xs text-slate-500">{pred.explanation}</p>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-4">
          <div className="rounded-md bg-slate-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Success Potential</span>
            <p className="text-xl font-bold text-navy-900 dark:text-white">
              {pred.success_probability !== null ? `${pred.success_probability.toFixed(1)}%` : "Insufficient Evidence"}
            </p>
          </div>
          <div className="rounded-md bg-slate-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Closure Risk</span>
            <p className="text-xl font-bold text-navy-900 dark:text-white">
              {pred.failure_probability !== null ? `${pred.failure_probability.toFixed(1)}%` : "N/A"}
            </p>
          </div>
          <div className="rounded-md bg-slate-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Model</span>
            <p className="text-base font-bold text-navy-900 dark:text-white">{pred.model_name || "N/A"}</p>
          </div>
          <div className="rounded-md bg-slate-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">ROC-AUC / Brier</span>
            <p className="text-base font-bold text-navy-900 dark:text-white">
              {pred.model_reliability?.roc_auc ?? "N/A"} / {pred.model_reliability?.brier_score ?? "N/A"}
            </p>
          </div>
        </div>
      </div>

      {rows.length > 0 && (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-bold text-navy-900 dark:text-white">Model Comparison</h3>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2">Algorithm</th>
                <th>Accuracy</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1-Score</th>
                <th>ROC-AUC</th>
                <th>CV ROC-AUC</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(([name, m]) => (
                <tr key={name} className="border-b border-slate-100 dark:border-slate-800">
                  <td className="py-2 font-semibold">{name}</td>
                  <td>{(m.accuracy * 100).toFixed(2)}%</td>
                  <td>{(m.precision * 100).toFixed(2)}%</td>
                  <td>{(m.recall * 100).toFixed(2)}%</td>
                  <td>{(m.f1_score * 100).toFixed(2)}%</td>
                  <td>{(m.roc_auc * 100).toFixed(2)}%</td>
                  <td>{m.cv_roc_auc_mean ? `${(m.cv_roc_auc_mean * 100).toFixed(2)}%` : "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export const MarketPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const m = result.market_validation;
  return (
    <div className="space-y-4 rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Market Validation</h2>
        <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">{m.data_reliability_label}</span>
      </div>
      <p className="text-xs text-slate-600 dark:text-slate-300"><strong>Attractiveness:</strong> {m.market_attractiveness} | <strong>Competition Intensity:</strong> {m.competition_intensity}</p>
      <p className="text-xs text-slate-600 dark:text-slate-300"><strong>Problem-Solution Fit:</strong> {m.problem_solution_fit}</p>
      <p className="text-xs text-slate-600 dark:text-slate-300"><strong>Trend Note:</strong> {m.industry_trend_note}</p>
      <h3 className="pt-2 text-sm font-bold text-navy-900 dark:text-white">Recommended Validation Experiments</h3>
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {m.validation_experiments.map((exp: any) => (
          <div key={exp.method} className="rounded-lg border border-blue-100 p-3 dark:border-slate-800">
            <p className="text-xs font-bold text-blue-700 dark:text-blue-300">{exp.method}</p>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{exp.goal}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export const FinancialPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const f = result.financial_analysis;
  return (
    <div className="space-y-6">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-bold text-navy-900 dark:text-white">Financial Feasibility</h2>
        <p className="mt-1 text-xs text-amber-700 dark:text-amber-300">Estimates based on provided assumptions.</p>
        <ul className="mt-3 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
          {f.indicators.map((i: string) => <li key={i}>{i}</li>)}
        </ul>
        {f.missing_inputs?.length > 0 && (
          <p className="mt-3 rounded-md bg-amber-50 p-3 text-xs text-amber-800">
            Missing inputs: {f.missing_inputs.join(", ")}.
          </p>
        )}
      </div>
      {f.monthly_projection?.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-bold">12-Month Projection</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={f.monthly_projection}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis tickFormatter={(val: number) => val < 0 ? `-$${Math.abs(Math.round(val / 1000))}k` : `$${Math.round(val / 1000)}k`} />
                <Tooltip formatter={(val: number) => {
                  const n = Number(val);
                  return n < 0 ? `-$${Math.abs(n).toLocaleString()}` : `$${n.toLocaleString()}`;
                }} />
                <Legend />
                <Line dataKey="revenue" name="Revenue" stroke="#1D4ED8" strokeWidth={2.5} />
                <Line dataKey="expenses" name="Expenses" stroke="#DC2626" strokeWidth={2.5} />
                <Line dataKey="net_profit_loss" name="Net P/L" stroke="#0EA5E9" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export const RiskPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const r = result.risk_assessment;
  return (
    <div className="space-y-6">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-bold text-navy-900 dark:text-white">
          Risk Assessment — {r.overall_risk_level} ({r.overall_risk_score}/100)
        </h2>
        <p className="mt-1 text-xs text-slate-500">{r.methodology_note}</p>
        <div className="mt-4 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={r.risk_dimensions} margin={{ bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="category"
                  tick={{ fontSize: 10 }}
                  tickFormatter={(v: string) => v.replace(" Risk", "")}
                  angle={-15}
                  textAnchor="end"
                />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Bar dataKey="score" name="Risk Score">
                  {r.risk_dimensions.map((d) => (
                    <Cell key={d.category} fill={d.score >= 75 ? "#DC2626" : d.score >= 55 ? "#EA580C" : "#1D4ED8"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {r.risk_dimensions.map((d) => (
          <div key={d.category} className="rounded-xl border border-blue-100 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-bold text-navy-900 dark:text-white">{d.category}</h4>
              <span className="rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-bold text-blue-700">
                {d.severity} ({d.score})
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{d.description}</p>
            <p className="mt-1 text-[11px] text-slate-500"><strong>Basis:</strong> {d.scoring_basis}</p>
            <p className="mt-1 text-xs text-emerald-700 dark:text-emerald-300"><strong>Mitigation:</strong> {d.mitigation_strategy}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export const CompetitorPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const c = result.competitor_analysis;
  return (
    <div className="space-y-4 rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Competitor Analysis</h2>
      <p className="text-xs font-semibold text-blue-700">{c.data_reliability_label}</p>
      <p className="text-xs text-slate-600 dark:text-slate-300">{c.summary}</p>
      {c.competitors?.length > 0 && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {c.competitors.map((comp: any, i: number) => (
            <div key={i} className="rounded-lg border border-blue-100 p-3 dark:border-slate-800">
              <h4 className="text-sm font-bold">{comp.name}</h4>
              <p className="text-xs text-slate-500">Product: {comp.product_or_service} | Pricing: {comp.pricing}</p>
              <p className="mt-1 text-xs">Strengths: {comp.strengths} | Weaknesses: {comp.weaknesses}</p>
              <p className="mt-1 text-xs text-blue-700 dark:text-blue-300">{comp.differentiation_opportunity}</p>
            </div>
          ))}
        </div>
      )}
      <h3 className="pt-2 text-sm font-bold">Research Next Steps</h3>
      <ul className="list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
        {c.research_suggestions.map((s: string) => <li key={s}>{s}</li>)}
      </ul>
    </div>
  );
};

export const SwotPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const s = result.swot_analysis;
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {[
          { title: "Strengths", items: s.strengths, border: "border-l-blue-600" },
          { title: "Weaknesses", items: s.weaknesses, border: "border-l-amber-500" },
          { title: "Opportunities", items: s.opportunities, border: "border-l-emerald-600" },
          { title: "Threats", items: s.threats, border: "border-l-rose-600" },
        ].map((q) => (
          <div key={q.title} className={`rounded-xl border border-blue-100 border-l-4 ${q.border} bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900`}>
            <h3 className="text-base font-bold text-navy-900 dark:text-white">{q.title}</h3>
            {q.items.length === 0 ? (
              <p className="mt-2 text-xs italic text-slate-500 dark:text-slate-400">
                No major items flagged in this quadrant from the submitted inputs.
              </p>
            ) : (
              <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
                {q.items.map((x, idx) => <li key={idx}>{x}</li>)}
              </ul>
            )}
          </div>
        ))}
      </div>
      <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">SWOT Actionable Strategies</h3>
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
          {s.actionable_strategies.map((st) => (
            <div key={st.quadrant} className="rounded-lg bg-blue-50/70 p-3 dark:bg-slate-800">
              <p className="text-xs font-bold text-blue-700 dark:text-blue-300">{st.quadrant}</p>
              <p className="mt-1 text-xs text-slate-700 dark:text-slate-300">{st.strategy}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const RecommendationsPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const plan = result.recommendations.phased_action_plan;
  const phases = [
    { label: "Immediate Actions (Days 1-30)", items: plan.immediate_actions },
    { label: "Short-Term Actions (Months 2-3)", items: plan.short_term_actions },
    { label: "Medium-Term Actions (Months 4-6)", items: plan.medium_term_actions },
  ];
  return (
    <div className="space-y-6">
      {phases.map((p) => (
        <div key={p.label} className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-extrabold text-navy-900 dark:text-white">{p.label}</h3>
          <div className="mt-3 space-y-3">
            {p.items.length === 0 ? (
              <p className="text-xs italic text-slate-500 dark:text-slate-400">
                No actions currently prioritized in this horizon for the submitted startup profile.
              </p>
            ) : (
              p.items.map((item: any, idx: number) => (
                <div key={idx} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold text-blue-700 dark:text-blue-300">{item.domain} — {item.title}</span>
                    <span className="text-[11px] font-semibold text-slate-500">
                      Impact: {item.impact} | Urgency: {item.urgency} | Feasibility: {item.feasibility}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{item.rationale}</p>
                </div>
              ))
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export const HistoryPage: React.FC<{
  history: HistoryItem[];
  onLoadResult: (res: ValidationResult) => void;
  onRefresh: () => void;
}> = ({ history, onLoadResult, onRefresh }) => {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [actionError, setActionError] = useState<string | null>(null);

  const filtered = history.filter((h) => {
    const q = query.trim().toLowerCase();
    if (!q) return true;
    return (
      h.startup_name.toLowerCase().includes(q) ||
      h.industry.toLowerCase().includes(q) ||
      h.stage.toLowerCase().includes(q)
    );
  });

  const handleView = async (id: number) => {
    setActionError(null);
    try {
      const detail = await fetchAnalysisDetail(id);
      onLoadResult(detail);
      navigate("/results");
    } catch (err: any) {
      setActionError(err?.message || "Failed to load evaluation record.");
    }
  };

  const handleDelete = async (id: number) => {
    setActionError(null);
    try {
      await deleteAnalysis(id);
      onRefresh();
    } catch (err: any) {
      setActionError(err?.message || "Failed to delete evaluation record.");
    }
  };

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-bold text-navy-900 dark:text-white">Evaluation History</h2>
        <div className="flex items-center gap-2">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search startup, industry, stage..."
              className="rounded-md border border-slate-300 bg-white py-1.5 pl-8 pr-3 text-xs text-slate-700 focus:border-blue-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
            />
          </div>
          <button
            onClick={onRefresh}
            className="rounded-md border border-slate-300 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            Refresh
          </button>
        </div>
      </div>
      {actionError && (
        <p className="mb-3 rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700">
          {actionError}
        </p>
      )}
      {filtered.length === 0 ? (
        <p className="text-xs text-slate-500">
          {history.length === 0 ? "No analyses persisted yet." : "No matching evaluations found."}
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2">ID</th>
                <th>Startup</th>
                <th>Industry</th>
                <th>Stage</th>
                <th>ML Prob.</th>
                <th>Readiness</th>
                <th>Risk</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((h) => (
                <tr key={h.analysis_id} className="border-b border-slate-100 dark:border-slate-800">
                  <td className="py-2 font-semibold">#{h.analysis_id}</td>
                  <td className="font-semibold text-navy-900 dark:text-white">{h.startup_name}</td>
                  <td>{h.industry}</td>
                  <td>{h.stage}</td>
                  <td>{h.success_probability !== null ? `${h.success_probability.toFixed(1)}%` : "Insufficient"}</td>
                  <td>{h.readiness_score}/100</td>
                  <td>{h.overall_risk_level}</td>
                  <td className="flex items-center gap-2 py-2">
                    <button onClick={() => handleView(h.analysis_id)} className="inline-flex items-center gap-1 rounded bg-blue-600 px-2 py-1 text-[11px] font-semibold text-white">
                      <Eye className="h-3 w-3" /> View
                    </button>
                    <a href={getPdfDownloadUrl(h.analysis_id)} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 rounded bg-navy-800 px-2 py-1 text-[11px] font-semibold text-white">
                      <FileDown className="h-3 w-3" /> PDF
                    </a>
                    <button onClick={() => handleDelete(h.analysis_id)} className="inline-flex items-center gap-1 rounded border border-rose-200 px-2 py-1 text-[11px] font-semibold text-rose-600">
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export const ReportsPage: React.FC<{ history: HistoryItem[] }> = ({ history }) => (
  <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
    <h2 className="text-lg font-bold text-navy-900 dark:text-white">PDF Reports</h2>
    <div className="mt-4 space-y-2">
      {history.length === 0 ? (
        <p className="text-xs text-slate-500">No reports available yet.</p>
      ) : (
        history.map((h) => (
          <div key={h.analysis_id} className="flex items-center justify-between rounded-md border border-slate-200 p-3 dark:border-slate-800">
            <div>
              <p className="text-sm font-bold text-navy-900 dark:text-white">{h.startup_name}</p>
              <p className="text-xs text-slate-500">{h.industry} • {h.stage} • Risk: {h.overall_risk_level}</p>
            </div>
            <a href={getPdfDownloadUrl(h.analysis_id)} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-navy-800">
              <FileDown className="h-4 w-4" /> Download PDF
            </a>
          </div>
        ))
      )}
    </div>
  </div>
);

export const AboutPage: React.FC = () => (
  <div className="space-y-4 rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
    <h2 className="text-lg font-bold text-navy-900 dark:text-white">
      About StartupIQ
    </h2>
    <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
      StartupIQ evaluates startup profiles using historical outcome modeling, financial feasibility
      calculations, market and competitor diagnostics, risk scoring, SWOT analysis, and downloadable PDF reports.
    </p>
    <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
      <strong>Limitations:</strong> Prediction scores are statistical estimates derived from historical
      startup records and do not guarantee future performance.
    </p>
    <p className="text-xs leading-relaxed text-slate-500 dark:text-slate-400">
      <strong>Attribution:</strong> Based on{" "}
      <a
        href="https://github.com/Bhavyasrinandala/ai-startup-success-prediction"
        target="_blank"
        rel="noreferrer"
        className="font-medium text-blue-600 underline dark:text-blue-400"
      >
        Bhavyasrinandala/ai-startup-success-prediction
      </a>
      .
    </p>
  </div>
);
