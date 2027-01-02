import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ValidationResult } from "../types/startup";

const formatUsdAxis = (val: number): string => {
  const abs = Math.abs(Math.round(val / 1000));
  return val < 0 ? `-$${abs}k` : `$${abs}k`;
};

const formatUsdTooltip = (val: number): string => {
  const n = Number(val);
  const abs = Math.abs(n).toLocaleString();
  return n < 0 ? `-$${abs}` : `$${abs}`;
};

const formatFeatureLabel = (raw: string): string => {
  const cleaned = raw.replace(/^num__/, "").replace(/^cat__/, "");
  const known: Record<string, string> = {
    funding_total_usd: "Total Funding",
    log_funding_total_usd: "Funding Scale",
    funding_rounds: "Funding Rounds",
    funding_per_round_usd: "Funding / Round",
    founded_year: "Founded Year",
    startup_age_years: "Startup Age",
    days_to_first_funding: "Time to 1st Funding",
    funding_span_days: "Funding Span",
    category_count: "Sector Count",
    has_homepage: "Web Presence",
    seed: "Seed Funding",
    venture: "Venture Funding",
    angel: "Angel Funding",
    grant: "Grant Funding",
    debt_financing: "Debt Financing",
    convertible_note: "Convertible Note",
    private_equity: "Private Equity",
    equity_crowdfunding: "Equity Crowdfunding",
    product_crowdfunding: "Product Crowdfunding",
    undisclosed: "Undisclosed Funding",
    round_A: "Series A",
    round_B: "Series B",
    round_C: "Series C",
    round_D: "Series D",
    round_E: "Series E",
    round_F: "Series F",
    round_G: "Series G",
    round_H: "Series H",
  };
  if (known[cleaned]) return known[cleaned];
  if (cleaned.startsWith("market_")) return `Sector: ${cleaned.slice(7)}`;
  if (cleaned.startsWith("country_code_")) return `Region: ${cleaned.slice(13)}`;
  return cleaned
    .replace(/_/g, " ")
    .replace(/\b\w/g, (ch) => ch.toUpperCase());
};

export const ChartsPanel: React.FC<{ result: ValidationResult }> = ({ result }) => {
  const { prediction, financial_analysis, risk_assessment } = result;

  const probData =
    prediction.success_probability !== null && prediction.failure_probability !== null
      ? [
          { name: "Exit / Acquisition Alignment", value: prediction.success_probability },
          { name: "Closure Risk Alignment", value: prediction.failure_probability },
        ]
      : [];

  const modelCompData = Object.entries(prediction.models_comparison || {}).map(([name, m]) => ({
    name: name.replace(" Regression", " Reg.").replace(" Boosting", " Boost"),
    rocAuc: Number((m.roc_auc * 100).toFixed(1)),
    f1Score: Number((m.f1_score * 100).toFixed(1)),
    accuracy: Number((m.accuracy * 100).toFixed(1)),
  }));

  const shapData = (
    prediction.important_factors.length > 0
      ? prediction.important_factors.map((f) => ({
          feature: formatFeatureLabel(f.feature).slice(0, 22),
          impact: Number(Math.abs(f.shap_contribution).toFixed(4)),
          direction: f.direction,
        }))
      : prediction.global_shap_importance.slice(0, 8).map((f) => ({
          feature: formatFeatureLabel(f.feature).slice(0, 22),
          impact: f.mean_abs_shap,
          direction: "Positive",
        }))
  );

  const projData = financial_analysis.monthly_projection || [];
  const riskData = risk_assessment.risk_dimensions.map((d) => ({
    name: d.category.replace(" Risk", ""),
    score: d.score,
    severity: d.severity,
  }));

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
      {/* 1. Prediction Probability Chart */}
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">
          Outcome Probability
        </h3>
        {probData.length > 0 ? (
          <div className="mt-3 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={probData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} label>
                  <Cell fill="#1D4ED8" />
                  <Cell fill="#DC2626" />
                </Pie>
                <Tooltip formatter={(val: number) => `${val.toFixed(1)}%`} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="mt-6 text-xs text-amber-700 dark:text-amber-300">
            Add funding and industry details to estimate outcome probability.
          </p>
        )}
      </div>

      {/* 2. Risk Distribution Chart */}
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">
          Risk by Dimension
        </h3>
        <div className="mt-3 h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={riskData} layout="vertical" margin={{ left: 25, right: 15 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
              <YAxis type="category" dataKey="name" width={115} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="score" name="Risk Score (0-100)" radius={[0, 4, 4, 0]}>
                {riskData.map((entry) => (
                  <Cell
                    key={entry.name}
                    fill={
                      entry.score >= 75
                        ? "#DC2626"
                        : entry.score >= 55
                        ? "#EA580C"
                        : entry.score >= 35
                        ? "#2563EB"
                        : "#0EA5E9"
                    }
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* 3. Revenue vs Expenses Comparison Chart */}
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">
          12-Month Financial Projection
        </h3>
        {projData.length > 0 ? (
          <div className="mt-3 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={projData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={formatUsdAxis} />
                <Tooltip formatter={(val: number) => formatUsdTooltip(val)} />
                <Legend />
                <Line type="monotone" dataKey="revenue" name="Revenue" stroke="#1D4ED8" strokeWidth={2.5} />
                <Line type="monotone" dataKey="expenses" name="Expenses" stroke="#DC2626" strokeWidth={2.5} />
                <Line type="monotone" dataKey="net_profit_loss" name="Net P/L" stroke="#0EA5E9" strokeDasharray="4 4" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="mt-6 text-xs text-slate-500">
            Enter monthly revenue and expenses to view projections.
          </p>
        )}
      </div>

      {/* 4. Key Factors Chart */}
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-sm font-bold text-navy-900 dark:text-white">
          Key Driving Factors
        </h3>
        {shapData.length > 0 ? (
          <div className="mt-3 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={shapData} layout="vertical" margin={{ left: 30, right: 15 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="feature" width={135} tick={{ fontSize: 10 }} />
                <Tooltip />
                <Bar dataKey="impact" name="Impact">
                  {shapData.map((entry) => (
                    <Cell
                      key={entry.feature}
                      fill={entry.direction === "Positive" ? "#1D4ED8" : "#EA580C"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="mt-6 text-xs text-slate-500">Factor weights are unavailable for this estimate.</p>
        )}
      </div>

      {/* 5. Model Performance Comparison Chart */}
      {modelCompData.length > 0 && (
        <div className="rounded-lg border border-slate-200 bg-white p-5 lg:col-span-2 dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-sm font-bold text-navy-900 dark:text-white">
            Model Comparison
          </h3>
          <div className="mt-3 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={modelCompData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" />
                <Tooltip formatter={(val: number) => `${val}%`} />
                <Legend />
                <Bar dataKey="rocAuc" name="ROC-AUC (%)" fill="#0A192F" radius={[4, 4, 0, 0]} />
                <Bar dataKey="f1Score" name="F1-Score (%)" fill="#1D4ED8" radius={[4, 4, 0, 0]} />
                <Bar dataKey="accuracy" name="Accuracy (%)" fill="#60A5FA" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};
