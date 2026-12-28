import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Loader2, Plus, RotateCcw, Save, Sparkles, Trash2 } from "lucide-react";
import { analyzeStartup } from "../services/api";
import { CompetitorEntry, StartupInput, ValidationResult } from "../types/startup";

const DRAFT_KEY = "startup_validation_draft_v1";

const EMPTY_FORM: StartupInput = {
  startup_name: "",
  startup_idea: "",
  industry: "",
  business_category: "",
  startup_location: "",
  country: "",
  founding_year: 2024,
  current_startup_stage: "Seed",

  problem_statement: "",
  proposed_solution: "",
  unique_selling_proposition: "",
  target_audience: "",
  customer_segment: "B2B",
  business_model: "SaaS Subscription",
  revenue_model: "Monthly / Annual Subscription",
  pricing_strategy: "",
  product_description: "",

  target_market: "",
  estimated_market_size: null,
  market_demand: "Medium",
  market_growth_estimate_pct: null,
  customer_problem_severity: "High",
  existing_competitors: "",
  competitors: [],
  competitive_advantage: "",

  initial_investment: null,
  available_capital: null,
  expected_monthly_revenue: null,
  expected_monthly_expenses: null,
  funding_requirements: null,
  estimated_cac: null,
  expected_profit_margin_pct: null,
  expected_break_even_months: null,

  number_of_founders: 2,
  team_size: 4,
  founder_experience_years: 4,
  technical_expertise_rating: 4,
  business_experience_rating: 3,
  team_skills: "",

  existing_customers: 0,
  monthly_customer_growth_pct: null,
  product_development_status: "MVP",
  revenue_generated: null,
  customer_retention_info: "",
  current_validation_status: "Pilot / Beta Users",
};

const EDITABLE_TEMPLATE: StartupInput = {
  startup_name: "FinPulse Analytics",
  startup_idea: "Automated real-time treasury and 13-week cash-flow forecasting platform for mid-market finance teams.",
  industry: "Software",
  business_category: "FinTech SaaS",
  startup_location: "Austin, TX",
  country: "USA",
  founding_year: 2024,
  current_startup_stage: "Seed",

  problem_statement: "Mid-market CFOs spend 15-20 hours weekly manually reconciling multi-bank balances in spreadsheets.",
  proposed_solution: "Direct bank + ERP API sync with automated anomaly alerts and rolling cash-runway simulations.",
  unique_selling_proposition: "Deploys in under 24 hours with zero manual CSV imports.",
  target_audience: "Mid-market CFOs & Controllers (50-500 employees)",
  customer_segment: "SMB",
  business_model: "SaaS Subscription",
  revenue_model: "Annual Tiered SaaS Subscription",
  pricing_strategy: "$499 - $1,499/month based on connected bank entities",
  product_description: "Cloud treasury cockpit with automated ERP reconciliation, burn monitoring, and cash alerts.",

  target_market: "North American Mid-Market Finance Teams",
  estimated_market_size: 2500000000,
  market_demand: "High",
  market_growth_estimate_pct: 18,
  customer_problem_severity: "High",
  existing_competitors: "Kyriba, Trovata",
  competitors: [
    {
      name: "Trovata",
      product_or_service: "Enterprise treasury automation",
      target_audience: "Mid-to-large enterprises",
      pricing: "",
      strengths: "Deep bank API integrations",
      weaknesses: "Higher enterprise onboarding cost",
    },
  ],
  competitive_advantage: "Self-serve ERP onboarding and transparent mid-market pricing.",

  initial_investment: 120000,
  available_capital: 380000,
  expected_monthly_revenue: 22000,
  expected_monthly_expenses: 40000,
  funding_requirements: 650000,
  estimated_cac: 1100,
  expected_profit_margin_pct: 76,
  expected_break_even_months: 18,

  number_of_founders: 2,
  team_size: 5,
  founder_experience_years: 6,
  technical_expertise_rating: 4.5,
  business_experience_rating: 4,
  team_skills: "Python, FinTech APIs, Accounting Automation, B2B Outbound Sales",

  existing_customers: 12,
  monthly_customer_growth_pct: 14,
  product_development_status: "Launched",
  revenue_generated: 95000,
  customer_retention_info: "94% net retention across initial cohort",
  current_validation_status: "Paying Customers",
};

interface AnalyzePageProps {
  onAnalysisComplete: (result: ValidationResult) => void;
}

export const AnalyzeStartupPage: React.FC<AnalyzePageProps> = ({ onAnalysisComplete }) => {
  const navigate = useNavigate();
  const [form, setForm] = useState<StartupInput>(() => {
    try {
      const saved = localStorage.getItem(DRAFT_KEY);
      return saved ? { ...EMPTY_FORM, ...JSON.parse(saved) } : EMPTY_FORM;
    } catch {
      return EMPTY_FORM;
    }
  });
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [noticeMsg, setNoticeMsg] = useState<string | null>(null);

  const setField = <K extends keyof StartupInput>(key: K, val: StartupInput[K]) => {
    setForm((prev) => ({ ...prev, [key]: val }));
  };

  const setOptionalNumber = (key: keyof StartupInput, raw: string) => {
    if (raw.trim() === "") {
      setField(key, null as any);
      return;
    }
    const num = Number(raw);
    if (!Number.isNaN(num)) {
      setField(key, num as any);
    }
  };

  const addCompetitor = () => {
    setForm((prev) => ({
      ...prev,
      competitors: [
        ...prev.competitors,
        { name: "", product_or_service: "", target_audience: "", pricing: "", strengths: "", weaknesses: "" },
      ],
    }));
  };

  const updateCompetitor = (idx: number, key: keyof CompetitorEntry, value: string) => {
    setForm((prev) => {
      const next = [...prev.competitors];
      next[idx] = { ...next[idx], [key]: value };
      return { ...prev, competitors: next };
    });
  };

  const removeCompetitor = (idx: number) => {
    setForm((prev) => ({
      ...prev,
      competitors: prev.competitors.filter((_, i) => i !== idx),
    }));
  };

  const handleSaveDraft = () => {
    localStorage.setItem(DRAFT_KEY, JSON.stringify(form));
    setNoticeMsg("Draft saved locally in browser storage.");
    setErrorMsg(null);
  };

  const handleReset = () => {
    localStorage.removeItem(DRAFT_KEY);
    setForm(EMPTY_FORM);
    setErrorMsg(null);
    setNoticeMsg("Form reset to blank fields.");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setNoticeMsg(null);
    setLoading(true);
    try {
      const sanitized: StartupInput = {
        ...form,
        competitors: form.competitors.filter((c) => c.name.trim().length > 0),
        existing_competitors: form.existing_competitors?.trim() || null,
        customer_retention_info: form.customer_retention_info?.trim() || null,
      };
      const result = await analyzeStartup(sanitized);
      onAnalysisComplete(result);
      navigate("/results");
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to analyze startup. Check required fields and backend connection.");
    } finally {
      setLoading(false);
    }
  };

  const inputCls =
    "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-blue-600 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white";
  const labelCls = "mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300";
  const sectionCls =
    "rounded-xl border border-blue-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900";

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-extrabold text-navy-900 dark:text-white">
            Startup Information Collection
          </h2>
          <p className="text-xs text-slate-500">
            Fields marked * are required. Leave optional quantitative fields blank if unknown — missing inputs are never fabricated.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => {
              setForm(EDITABLE_TEMPLATE);
              setNoticeMsg("Loaded editable example template for quick testing.");
            }}
            className="inline-flex items-center gap-1.5 rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-xs font-semibold text-navy-900 hover:bg-blue-100"
          >
            <Sparkles className="h-3.5 w-3.5 text-blue-600" />
            Load Editable Example
          </button>
          <button
            type="button"
            onClick={handleSaveDraft}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <Save className="h-3.5 w-3.5" />
            Save Draft
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset Form
          </button>
        </div>
      </div>

      {noticeMsg && (
        <div className="rounded-lg border border-blue-200 bg-blue-50 px-4 py-2.5 text-xs font-medium text-blue-800">
          {noticeMsg}
        </div>
      )}
      {errorMsg && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-800">
          {errorMsg}
        </div>
      )}

      {/* SECTION A */}
      <section className={sectionCls}>
        <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
          Section A: Basic Startup Information
        </h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div>
            <label className={labelCls}>Startup Name *</label>
            <input required minLength={2} className={inputCls} value={form.startup_name} onChange={(e) => setField("startup_name", e.target.value)} placeholder="e.g., FinPulse AI" />
          </div>
          <div>
            <label className={labelCls}>Industry * (e.g., Software, Biotechnology, Health Care)</label>
            <input required minLength={2} className={inputCls} value={form.industry} onChange={(e) => setField("industry", e.target.value)} placeholder="e.g., Software" />
          </div>
          <div>
            <label className={labelCls}>Business Category *</label>
            <input required minLength={2} className={inputCls} value={form.business_category} onChange={(e) => setField("business_category", e.target.value)} placeholder="e.g., FinTech SaaS" />
          </div>
          <div>
            <label className={labelCls}>Startup Location (City/State) *</label>
            <input required minLength={2} className={inputCls} value={form.startup_location} onChange={(e) => setField("startup_location", e.target.value)} placeholder="e.g., Austin, TX" />
          </div>
          <div>
            <label className={labelCls}>Country *</label>
            <input required minLength={2} className={inputCls} value={form.country} onChange={(e) => setField("country", e.target.value)} placeholder="e.g., USA, India, GBR" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className={labelCls}>Founding Year (Optional)</label>
              <input type="number" min={1950} max={2035} className={inputCls} value={form.founding_year ?? ""} onChange={(e) => setOptionalNumber("founding_year", e.target.value)} />
            </div>
            <div>
              <label className={labelCls}>Current Stage *</label>
              <select className={inputCls} value={form.current_startup_stage} onChange={(e) => setField("current_startup_stage", e.target.value)}>
                {["Idea", "MVP", "Pre-Seed", "Seed", "Series A", "Series B+", "Growth"].map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="md:col-span-3">
            <label className={labelCls}>Startup Idea Summary * (min 10 chars)</label>
            <textarea required minLength={10} rows={2} className={inputCls} value={form.startup_idea} onChange={(e) => setField("startup_idea", e.target.value)} placeholder="Describe your startup idea concisely..." />
          </div>
        </div>
      </section>

      {/* SECTION B */}
      <section className={sectionCls}>
        <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
          Section B: Idea and Business Model
        </h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div>
            <label className={labelCls}>Problem Statement * (min 10 chars)</label>
            <textarea required minLength={10} rows={2} className={inputCls} value={form.problem_statement} onChange={(e) => setField("problem_statement", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Proposed Solution * (min 10 chars)</label>
            <textarea required minLength={10} rows={2} className={inputCls} value={form.proposed_solution} onChange={(e) => setField("proposed_solution", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Unique Selling Proposition *</label>
            <input required minLength={5} className={inputCls} value={form.unique_selling_proposition} onChange={(e) => setField("unique_selling_proposition", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Target Audience *</label>
            <input required minLength={2} className={inputCls} value={form.target_audience} onChange={(e) => setField("target_audience", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Customer Segment *</label>
            <select className={inputCls} value={form.customer_segment} onChange={(e) => setField("customer_segment", e.target.value)}>
              {["B2B", "B2C", "B2B2C", "Enterprise", "SMB", "Government / Edu"].map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <div>
            <label className={labelCls}>Business Model *</label>
            <input required minLength={2} className={inputCls} value={form.business_model} onChange={(e) => setField("business_model", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Revenue Model *</label>
            <input required minLength={2} className={inputCls} value={form.revenue_model} onChange={(e) => setField("revenue_model", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Pricing Strategy *</label>
            <input required minLength={2} className={inputCls} value={form.pricing_strategy} onChange={(e) => setField("pricing_strategy", e.target.value)} placeholder="e.g., $99/mo Pro, $499/mo Team" />
          </div>
          <div className="md:col-span-2">
            <label className={labelCls}>Product or Service Description * (min 10 chars)</label>
            <textarea required minLength={10} rows={2} className={inputCls} value={form.product_description} onChange={(e) => setField("product_description", e.target.value)} />
          </div>
        </div>
      </section>

      {/* SECTION C */}
      <section className={sectionCls}>
        <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
          Section C: Market Information
        </h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div>
            <label className={labelCls}>Target Market *</label>
            <input required minLength={2} className={inputCls} value={form.target_market} onChange={(e) => setField("target_market", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Estimated Market Size USD (Optional)</label>
            <input type="number" min={1} className={inputCls} value={form.estimated_market_size ?? ""} onChange={(e) => setOptionalNumber("estimated_market_size", e.target.value)} placeholder="Leave blank if unknown" />
          </div>
          <div>
            <label className={labelCls}>Market Growth Estimate % (Optional)</label>
            <input type="number" step="0.1" min={-50} max={500} className={inputCls} value={form.market_growth_estimate_pct ?? ""} onChange={(e) => setOptionalNumber("market_growth_estimate_pct", e.target.value)} placeholder="e.g., 15" />
          </div>
          <div>
            <label className={labelCls}>Market Demand *</label>
            <select className={inputCls} value={form.market_demand} onChange={(e) => setField("market_demand", e.target.value)}>
              {["Low", "Medium", "High"].map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <div>
            <label className={labelCls}>Customer Problem Severity *</label>
            <select className={inputCls} value={form.customer_problem_severity} onChange={(e) => setField("customer_problem_severity", e.target.value)}>
              {["Low", "Medium", "High", "Critical"].map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label className={labelCls}>Competitive Advantage *</label>
            <input required minLength={3} className={inputCls} value={form.competitive_advantage} onChange={(e) => setField("competitive_advantage", e.target.value)} />
          </div>
          <div className="md:col-span-3">
            <label className={labelCls}>Existing Competitors (Optional, comma-separated names)</label>
            <input className={inputCls} value={form.existing_competitors ?? ""} onChange={(e) => setField("existing_competitors", e.target.value)} placeholder="e.g., Competitor A, Competitor B" />
          </div>
        </div>

        <div className="mt-4">
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
              Detailed Competitor Profiles (Optional)
            </span>
            <button type="button" onClick={addCompetitor} className="inline-flex items-center gap-1 rounded-md border border-blue-200 bg-blue-50 px-2.5 py-1 text-xs font-semibold text-blue-700 hover:bg-blue-100">
              <Plus className="h-3.5 w-3.5" /> Add Competitor
            </button>
          </div>
          {form.competitors.map((comp, idx) => (
            <div key={idx} className="mb-2 grid grid-cols-1 gap-2 rounded-lg border border-slate-200 p-3 md:grid-cols-6 dark:border-slate-700">
              <input className={inputCls} placeholder="Name *" value={comp.name} onChange={(e) => updateCompetitor(idx, "name", e.target.value)} />
              <input className={inputCls} placeholder="Product/Service" value={comp.product_or_service || ""} onChange={(e) => updateCompetitor(idx, "product_or_service", e.target.value)} />
              <input className={inputCls} placeholder="Target Audience" value={comp.target_audience || ""} onChange={(e) => updateCompetitor(idx, "target_audience", e.target.value)} />
              <input className={inputCls} placeholder="Verified Pricing" value={comp.pricing || ""} onChange={(e) => updateCompetitor(idx, "pricing", e.target.value)} />
              <input className={inputCls} placeholder="Strengths / Weaknesses" value={comp.strengths || ""} onChange={(e) => updateCompetitor(idx, "strengths", e.target.value)} />
              <button type="button" onClick={() => removeCompetitor(idx)} className="inline-flex items-center justify-center rounded-lg border border-rose-200 text-rose-600 hover:bg-rose-50">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* SECTION D */}
      <section className={sectionCls}>
        <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
          Section D: Financial Information (Optional — Leave Blank If Unknown)
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className={labelCls}>Initial Investment (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.initial_investment ?? ""} onChange={(e) => setOptionalNumber("initial_investment", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Available Capital (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.available_capital ?? ""} onChange={(e) => setOptionalNumber("available_capital", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Expected Monthly Revenue (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.expected_monthly_revenue ?? ""} onChange={(e) => setOptionalNumber("expected_monthly_revenue", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Expected Monthly Expenses (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.expected_monthly_expenses ?? ""} onChange={(e) => setOptionalNumber("expected_monthly_expenses", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Funding Requirements (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.funding_requirements ?? ""} onChange={(e) => setOptionalNumber("funding_requirements", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Estimated CAC (USD)</label>
            <input type="number" min={0} className={inputCls} value={form.estimated_cac ?? ""} onChange={(e) => setOptionalNumber("estimated_cac", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Expected Profit Margin (%)</label>
            <input type="number" min={-100} max={100} step="0.1" className={inputCls} value={form.expected_profit_margin_pct ?? ""} onChange={(e) => setOptionalNumber("expected_profit_margin_pct", e.target.value)} />
          </div>
          <div>
            <label className={labelCls}>Expected Break-Even (Months)</label>
            <input type="number" min={1} max={240} className={inputCls} value={form.expected_break_even_months ?? ""} onChange={(e) => setOptionalNumber("expected_break_even_months", e.target.value)} />
          </div>
        </div>
      </section>

      {/* SECTION E & F */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className={sectionCls}>
          <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
            Section E: Team Information
          </h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelCls}>Number of Founders *</label>
              <input required type="number" min={1} max={50} className={inputCls} value={form.number_of_founders} onChange={(e) => setField("number_of_founders", Number(e.target.value))} />
            </div>
            <div>
              <label className={labelCls}>Team Size *</label>
              <input required type="number" min={1} max={50000} className={inputCls} value={form.team_size} onChange={(e) => setField("team_size", Number(e.target.value))} />
            </div>
            <div>
              <label className={labelCls}>Founder Experience (Years) *</label>
              <input required type="number" min={0} max={60} step="0.5" className={inputCls} value={form.founder_experience_years} onChange={(e) => setField("founder_experience_years", Number(e.target.value))} />
            </div>
            <div>
              <label className={labelCls}>Technical Expertise (1-5) *</label>
              <input required type="number" min={1} max={5} step="0.5" className={inputCls} value={form.technical_expertise_rating} onChange={(e) => setField("technical_expertise_rating", Number(e.target.value))} />
            </div>
            <div>
              <label className={labelCls}>Business Experience (1-5) *</label>
              <input required type="number" min={1} max={5} step="0.5" className={inputCls} value={form.business_experience_rating} onChange={(e) => setField("business_experience_rating", Number(e.target.value))} />
            </div>
            <div className="col-span-2">
              <label className={labelCls}>Team Skills *</label>
              <input required minLength={2} className={inputCls} value={form.team_skills} onChange={(e) => setField("team_skills", e.target.value)} placeholder="e.g., Full-Stack, ML, Enterprise Sales" />
            </div>
          </div>
        </section>

        <section className={sectionCls}>
          <h3 className="mb-4 border-b border-slate-100 pb-2 text-sm font-bold uppercase tracking-wider text-navy-800 dark:border-slate-800 dark:text-blue-300">
            Section F: Customer Traction
          </h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelCls}>Existing Customers *</label>
              <input required type="number" min={0} className={inputCls} value={form.existing_customers} onChange={(e) => setField("existing_customers", Number(e.target.value))} />
            </div>
            <div>
              <label className={labelCls}>Monthly Growth % (Optional)</label>
              <input type="number" min={-100} max={1000} step="0.5" className={inputCls} value={form.monthly_customer_growth_pct ?? ""} onChange={(e) => setOptionalNumber("monthly_customer_growth_pct", e.target.value)} />
            </div>
            <div>
              <label className={labelCls}>Product Status *</label>
              <select className={inputCls} value={form.product_development_status} onChange={(e) => setField("product_development_status", e.target.value)}>
                {["Concept", "Wireframe / Prototype", "MVP", "Beta", "Launched", "Scaling"].map((p) => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>
            <div>
              <label className={labelCls}>Validation Status *</label>
              <select className={inputCls} value={form.current_validation_status} onChange={(e) => setField("current_validation_status", e.target.value)}>
                {["Idea Only", "Unvalidated", "Waitlist / Surveys", "Pilot / Beta Users", "Paying Customers"].map((v) => (
                  <option key={v} value={v}>{v}</option>
                ))}
              </select>
            </div>
            <div>
              <label className={labelCls}>Revenue Generated USD (Optional)</label>
              <input type="number" min={0} className={inputCls} value={form.revenue_generated ?? ""} onChange={(e) => setOptionalNumber("revenue_generated", e.target.value)} />
            </div>
            <div>
              <label className={labelCls}>Retention Info (Optional)</label>
              <input className={inputCls} value={form.customer_retention_info ?? ""} onChange={(e) => setField("customer_retention_info", e.target.value)} placeholder="e.g., 92% monthly retention" />
            </div>
          </div>
        </section>
      </div>

      <div className="flex justify-end">
        <button
          type="submit"
          disabled={loading}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-8 py-4 text-sm font-extrabold uppercase tracking-wider text-white shadow-lg transition hover:bg-navy-800 disabled:opacity-60 sm:w-auto"
        >
          {loading ? (
            <>
              <Loader2 className="h-5 w-5 animate-spin" />
              <span>Running Validation Pipeline...</span>
            </>
          ) : (
            <span>ANALYZE MY STARTUP</span>
          )}
        </button>
      </div>
    </form>
  );
};
