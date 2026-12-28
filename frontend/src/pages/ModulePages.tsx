import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, FileDown, Trash2 } from "lucide-react";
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
  <div className="rounded-xl border border-blue-100 bg-white p-8 text-center shadow-sm dark:border-slate-800 dark:bg-slate-900">
    <h3 className="text-base font-bold text-navy-900 dark:text-white">No Active Analysis Loaded</h3>
    <p className="mt-1 text-xs text-slate-500">
      Run a new evaluation under Analyze Startup or load one from Analysis History.
    </p>
    <Link to="/analyze" className="mt-4 inline-block rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white">
      Analyze Startup
    </Link>
  </div>
);

export const PredictionPage: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) return <EmptyState />;
  const pred = result.prediction;
  const rows = Object.entries(pred.models_comparison || {});

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Startup Success Prediction (ML + SHAP)</h2>
        <p className="mt-1 text-xs text-slate-500">{pred.explanation}</p>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-4">
          <div className="rounded-lg bg-blue-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Success Probability</span>
            <p className="text-xl font-bold text-navy-900 dark:text-white">
              {pred.success_probability !== null ? `${pred.success_probability.toFixed(1)}%` : "Insufficient Evidence"}
            </p>
          </div>
          <div className="rounded-lg bg-blue-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Failure Risk Estimate</span>
            <p className="text-xl font-bold text-navy-900 dark:text-white">
              {pred.failure_probability !== null ? `${pred.failure_probability.toFixed(1)}%` : "N/A"}
            </p>
          </div>
          <div className="rounded-lg bg-blue-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Selected Classifier</span>
            <p className="text-base font-bold text-navy-900 dark:text-white">{pred.model_name || "N/A"}</p>
          </div>
          <div className="rounded-lg bg-blue-50 p-3 dark:bg-slate-800">
            <span className="text-[11px] font-semibold text-slate-500">Holdout ROC-AUC / Brier</span>
            <p className="text-base font-bold text-navy-900 dark:text-white">
              {pred.model_reliability?.roc_auc ?? "N/A"} / {pred.model_reliability?.brier_score ?? "N/A"}
            </p>
          </div>
        </div>
      </div>

      {rows.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-bold text-navy-900 dark:text-white">5-Algorithm Evaluation Matrix (Real Holdout Results)</h3>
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
      <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Financial Feasibility Analysis</h2>
        <p className="mt-1 text-xs font-semibold text-amber-700">{f.forecast_disclaimer}</p>
        <ul className="mt-3 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
          {f.indicators.map((i: string) => <li key={i}>{i}</li>)}
        </ul>
        {f.missing_inputs?.length > 0 && (
          <p className="mt-3 rounded-lg bg-amber-50 p-3 text-xs text-amber-800">
            Missing financial inputs needed for full analysis: {f.missing_inputs.join(", ")}.
          </p>
        )}
      </div>
      {f.monthly_projection?.length > 0 && (
        <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-bold">12-Month Estimated Revenue, Expenses & Profit</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={f.monthly_projection}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line dataKey="revenue" name="Revenue ($)" stroke="#1D4ED8" strokeWidth={2.5} />
                <Line dataKey="expenses" name="Expenses ($)" stroke="#DC2626" strokeWidth={2.5} />
                <Line dataKey="net_profit_loss" name="Net P/L ($)" stroke="#0EA5E9" />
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
      <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">
          Business Risk Assessment — {r.overall_risk_level} ({r.overall_risk_score}/100)
        </h2>
        <p className="mt-1 text-xs text-slate-500">{r.methodology_note}</p>
        <div className="mt-4 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={r.risk_dimensions}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="category" tick={{ fontSize: 10 }} />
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
            <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
              {q.items.map((x, idx) => <li key={idx}>{x}</li>)}
            </ul>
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
            {p.items.map((item: any, idx: number) => (
              <div key={idx} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-bold text-blue-700 dark:text-blue-300">{item.domain} — {item.title}</span>
                  <span className="text-[11px] font-semibold text-slate-500">
                    Impact: {item.impact} | Urgency: {item.urgency} | Feasibility: {item.feasibility}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{item.rationale}</p>
              </div>
            ))}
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

  const handleView = async (id: number) => {
    const detail = await fetchAnalysisDetail(id);
    onLoadResult(detail);
    navigate("/results");
  };

  const handleDelete = async (id: number) => {
    await deleteAnalysis(id);
    onRefresh();
  };

  return (
    <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Analysis History</h2>
        <button onClick={onRefresh} className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700">
          Refresh
        </button>
      </div>
      {history.length === 0 ? (
        <p className="text-xs text-slate-500">No analyses persisted yet.</p>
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
              {history.map((h) => (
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
  <div className="rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
    <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">Download Validation PDF Reports</h2>
    <p className="mt-1 text-xs text-slate-500">Generated dynamically with ReportLab from stored startup analyses.</p>
    <div className="mt-4 space-y-2">
      {history.length === 0 ? (
        <p className="text-xs text-slate-500">Run an analysis first to generate downloadable PDF reports.</p>
      ) : (
        history.map((h) => (
          <div key={h.analysis_id} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 dark:border-slate-800">
            <div>
              <p className="text-sm font-bold text-navy-900 dark:text-white">{h.startup_name}</p>
              <p className="text-xs text-slate-500">{h.industry} • {h.stage} • Risk: {h.overall_risk_level}</p>
            </div>
            <a href={getPdfDownloadUrl(h.analysis_id)} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-navy-800">
              <FileDown className="h-4 w-4" /> Download PDF
            </a>
          </div>
        ))
      )}
    </div>
  </div>
);

export const AboutPage: React.FC = () => (
  <div className="space-y-4 rounded-xl border border-blue-100 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
    <h2 className="text-lg font-extrabold text-navy-900 dark:text-white">
      About AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM
    </h2>
    <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
      This platform combines historical venture outcome modeling (Scikit-learn & calibrated XGBoost with SHAP
      explainability), deterministic financial feasibility math, transparent 8-dimension risk assessment,
      SWOT diagnostics, optional LLM idea evaluation, PostgreSQL/SQLite persistence, and ReportLab PDF export.
    </p>
    <p className="text-xs leading-relaxed text-slate-600 dark:text-slate-300">
      <strong>Integrity Guarantee:</strong> ML predictions are statistical estimates calibrated on 6,295
      historical Crunchbase startups with documented acquired or closed outcomes (active operating startups
      are excluded from binary success labels). No synthetic training data or fabricated competitor/financial
      metrics are ever generated.
    </p>
  </div>
);
