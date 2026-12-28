export interface CompetitorEntry {
  name: string;
  product_or_service?: string;
  target_audience?: string;
  pricing?: string;
  strengths?: string;
  weaknesses?: string;
}

export interface StartupInput {
  startup_name: string;
  startup_idea: string;
  industry: string;
  business_category: string;
  startup_location: string;
  country: string;
  founding_year: number | null;
  current_startup_stage: string;

  problem_statement: string;
  proposed_solution: string;
  unique_selling_proposition: string;
  target_audience: string;
  customer_segment: string;
  business_model: string;
  revenue_model: string;
  pricing_strategy: string;
  product_description: string;

  target_market: string;
  estimated_market_size: number | null;
  market_demand: string;
  market_growth_estimate_pct: number | null;
  customer_problem_severity: string;
  existing_competitors: string | null;
  competitors: CompetitorEntry[];
  competitive_advantage: string;

  initial_investment: number | null;
  available_capital: number | null;
  expected_monthly_revenue: number | null;
  expected_monthly_expenses: number | null;
  funding_requirements: number | null;
  estimated_cac: number | null;
  expected_profit_margin_pct: number | null;
  expected_break_even_months: number | null;

  number_of_founders: number;
  team_size: number;
  founder_experience_years: number;
  technical_expertise_rating: number;
  business_experience_rating: number;
  team_skills: string;

  existing_customers: number;
  monthly_customer_growth_pct: number | null;
  product_development_status: string;
  revenue_generated: number | null;
  customer_retention_info: string | null;
  current_validation_status: string;
}

export interface PredictionFactor {
  feature: string;
  shap_contribution: number;
  direction: "Positive" | "Negative";
}

export interface GlobalShapItem {
  feature: string;
  mean_abs_shap: number;
}

export interface ModelMetrics {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  brier_score: number;
  cv_roc_auc_mean?: number;
  confusion_matrix?: number[][];
}

export interface PredictionResult {
  model_status: string;
  evidence_sufficient: boolean;
  predicted_outcome_category: string;
  success_probability: number | null;
  failure_probability: number | null;
  model_name: string | null;
  calibrated: boolean;
  model_reliability: Record<string, any>;
  important_factors: PredictionFactor[];
  global_shap_importance: GlobalShapItem[];
  models_comparison: Record<string, ModelMetrics>;
  explanation: string;
}

export interface ValidationResult {
  analysis_id: number | null;
  database_persisted: boolean;
  analyzed_at: string;
  startup_input: StartupInput;
  readiness_score: {
    score: number;
    scale: string;
    breakdown: Record<string, number>;
    methodology: string;
  };
  ai_idea_analysis: Record<string, any>;
  prediction: PredictionResult;
  market_validation: Record<string, any>;
  financial_analysis: Record<string, any>;
  risk_assessment: {
    methodology_note: string;
    overall_risk_score: number;
    overall_risk_level: string;
    risk_dimensions: Array<{
      category: string;
      score: number;
      severity: string;
      likelihood: string;
      description: string;
      scoring_basis: string;
      business_impact: string;
      mitigation_strategy: string;
    }>;
  };
  competitor_analysis: Record<string, any>;
  swot_analysis: {
    strengths: string[];
    weaknesses: string[];
    opportunities: string[];
    threats: string[];
    actionable_strategies: Array<{ quadrant: string; strategy: string }>;
  };
  recommendations: {
    prioritized_recommendations: Array<{
      domain: string;
      title: string;
      rationale: string;
      impact: string;
      feasibility: string;
      urgency: string;
      priority_score: number;
      phase: string;
    }>;
    phased_action_plan: {
      immediate_actions: any[];
      short_term_actions: any[];
      medium_term_actions: any[];
    };
  };
  final_validation_summary: string;
  pdf_report_path: string | null;
}

export interface HistoryItem {
  analysis_id: number;
  startup_name: string;
  industry: string;
  stage: string;
  readiness_score: number;
  success_probability: number | null;
  overall_risk_level: string;
  market_attractiveness: string;
  has_pdf_report: boolean;
  created_at: string | null;
}

export interface HealthStatus {
  status: string;
  app_name: string;
  environment: string;
  database_connected: boolean;
  database_backend: string;
  database_status: string;
  ml_model_ready: boolean;
  llm_provider: string;
  llm_configured: boolean;
}
