import React from "react";
import { ValidationResult } from "../types/startup";

export const SummaryCards: React.FC<{ result: ValidationResult }> = ({ result }) => {
  const { prediction, market_validation, financial_analysis, risk_assessment, readiness_score } = result;

  const probDisplay =
    prediction.success_probability !== null
      ? `${prediction.success_probability.toFixed(1)}%`
      : "Insufficient Evidence";

  const cards = [
    {
      label: "Estimated Success Potential",
      value: probDisplay,
      sub: prediction.success_probability !== null ? "Calibrated ML statistical estimate" : "Complete funding/industry profile",
      accent: "border-t-blue-600",
    },
    {
      label: "Predicted Outcome",
      value: prediction.predicted_outcome_category,
      sub: `Readiness Rubric: ${readiness_score.score}/100`,
      accent: "border-t-navy-800",
    },
    {
      label: "Market Attractiveness",
      value: market_validation.market_attractiveness,
      sub: market_validation.competition_intensity,
      accent: "border-t-sky-500",
    },
    {
      label: "Financial Feasibility",
      value: financial_analysis.feasibility_status,
      sub:
        financial_analysis.runway_months !== null
          ? `Est. Runway: ${financial_analysis.runway_months} mo`
          : "Based on provided financials",
      accent: "border-t-emerald-600",
    },
    {
      label: "Overall Business Risk",
      value: `${risk_assessment.overall_risk_level} (${risk_assessment.overall_risk_score})`,
      sub: "Scale 0-100 across 8 dimensions",
      accent: "border-t-amber-500",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
      {cards.map((c) => (
        <div
          key={c.label}
          className={`rounded-xl border border-blue-100 border-t-4 ${c.accent} bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900`}
        >
          <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
            {c.label}
          </p>
          <p className="mt-2 text-lg font-bold text-navy-900 dark:text-white">{c.value}</p>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{c.sub}</p>
        </div>
      ))}
    </div>
  );
};
