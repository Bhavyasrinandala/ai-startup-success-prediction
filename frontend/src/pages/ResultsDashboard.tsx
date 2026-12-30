import React from "react";
import { Link } from "react-router-dom";
import { FileDown } from "lucide-react";
import { ChartsPanel } from "../components/ChartsPanel";
import { SummaryCards } from "../components/SummaryCards";
import { getPdfDownloadUrl } from "../services/api";
import { ValidationResult } from "../types/startup";

export const ResultsDashboard: React.FC<{ result: ValidationResult | null }> = ({ result }) => {
  if (!result) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-8 text-center dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-lg font-bold text-navy-900 dark:text-white">No Evaluation Loaded</h3>
        <p className="mt-1 text-sm text-slate-500">
          Start a new evaluation or open one from History.
        </p>
        <Link
          to="/analyze"
          className="mt-4 inline-block rounded-md bg-blue-600 px-5 py-2.5 text-xs font-semibold text-white hover:bg-navy-800"
        >
          New Evaluation
        </Link>
      </div>
    );
  }

  const {
    startup_input,
    ai_idea_analysis,
    prediction,
    market_validation,
    financial_analysis,
    risk_assessment,
    competitor_analysis,
    swot_analysis,
    recommendations,
    final_validation_summary,
    analysis_id,
  } = result;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <div>
          <h2 className="text-2xl font-bold text-navy-900 dark:text-white">
            {startup_input.startup_name}
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            {startup_input.industry} • {startup_input.current_startup_stage} • {startup_input.startup_location},{" "}
            {startup_input.country} • {new Date(result.analyzed_at).toLocaleDateString()}
          </p>
        </div>
        {analysis_id !== null && (
          <a
            href={getPdfDownloadUrl(analysis_id)}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 rounded-md bg-navy-900 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700"
          >
            <FileDown className="h-4 w-4" />
            Download PDF
          </a>
        )}
      </div>

      <SummaryCards result={result} />

      <ChartsPanel result={result} />

      {/* Detailed Sections */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-bold text-navy-900 dark:text-white">
            Idea Summary
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
            {ai_idea_analysis.startup_idea_summary}
          </p>
          <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
            <strong>Problem–Solution Fit:</strong> {ai_idea_analysis.problem_solution_fit}
          </p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-bold text-navy-900 dark:text-white">
            Prediction Summary
          </h3>
          <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
            {prediction.explanation}
          </p>
          <p className="mt-2 text-[11px] text-amber-700 dark:text-amber-300">
            Statistical estimate based on historical outcomes — not a guarantee.
          </p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-bold text-navy-900 dark:text-white">
            Market &amp; Competitors
          </h3>
          <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">{market_validation.problem_solution_fit}</p>
          <p className="mt-2 text-xs text-slate-600 dark:text-slate-300">
            <strong>Competitors:</strong> {competitor_analysis.summary}
          </p>
        </div>

        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-bold text-navy-900 dark:text-white">
            Financial Summary
          </h3>
          <p className="mt-1 text-[11px] text-amber-700 dark:text-amber-300">Estimates based on your inputs.</p>
          <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
            {(financial_analysis.indicators || []).map((ind: string) => (
              <li key={ind}>{ind}</li>
            ))}
          </ul>
        </div>
      </div>

      {/* SWOT 4 Cards */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {[
          { title: "Strengths", items: swot_analysis.strengths, cls: "border-l-blue-600" },
          { title: "Weaknesses", items: swot_analysis.weaknesses, cls: "border-l-amber-500" },
          { title: "Opportunities", items: swot_analysis.opportunities, cls: "border-l-emerald-600" },
          { title: "Threats", items: swot_analysis.threats, cls: "border-l-rose-600" },
        ].map((box) => (
          <div
            key={box.title}
            className={`rounded-xl border border-blue-100 border-l-4 ${box.cls} bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900`}
          >
            <h4 className="text-sm font-bold text-navy-900 dark:text-white">{box.title}</h4>
            {box.items.length === 0 ? (
              <p className="mt-2 text-xs italic text-slate-500 dark:text-slate-400">
                No major items flagged in this quadrant from the submitted inputs.
              </p>
            ) : (
              <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-600 dark:text-slate-300">
                {box.items.map((it, idx) => (
                  <li key={idx}>{it}</li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>

      {/* Final Summary & Recommendations */}
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">
          Key Recommendations
        </h3>
        <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
          {final_validation_summary}
        </p>
        <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-3">
          {recommendations.prioritized_recommendations.slice(0, 6).map((rec, i) => (
            <div key={i} className="rounded-md border border-slate-200 bg-slate-50 p-3 dark:border-slate-700 dark:bg-slate-800">
              <span className="text-[10px] font-bold uppercase text-blue-600">{rec.phase}</span>
              <p className="mt-1 text-xs font-bold text-navy-900 dark:text-white">{rec.title}</p>
              <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">{rec.rationale}</p>
            </div>
          ))}
        </div>
        <p className="mt-3 text-[11px] text-slate-500">
          Risk Score: {risk_assessment.overall_risk_level} ({risk_assessment.overall_risk_score}/100)
        </p>
      </div>
    </div>
  );
};
