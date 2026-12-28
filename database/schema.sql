-- PostgreSQL Schema for AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM

CREATE TABLE IF NOT EXISTS startup_submissions (
    id SERIAL PRIMARY KEY,
    startup_name VARCHAR(200) NOT NULL,
    startup_idea TEXT NOT NULL,
    industry VARCHAR(120) NOT NULL,
    business_category VARCHAR(120) NOT NULL,
    startup_location VARCHAR(150) NOT NULL,
    country VARCHAR(100) NOT NULL,
    founding_year INTEGER NULL,
    current_startup_stage VARCHAR(60) NOT NULL,
    raw_input_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS startup_analyses (
    id SERIAL PRIMARY KEY,
    submission_id INTEGER NOT NULL REFERENCES startup_submissions(id) ON DELETE CASCADE,
    readiness_score DOUBLE PRECISION NOT NULL,
    market_attractiveness VARCHAR(80) NOT NULL,
    ai_idea_summary_json TEXT NOT NULL,
    market_analysis_json TEXT NOT NULL,
    competitor_analysis_json TEXT NOT NULL,
    swot_analysis_json TEXT NOT NULL,
    validation_summary TEXT NOT NULL,
    pdf_report_path VARCHAR(500) NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prediction_results (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES startup_analyses(id) ON DELETE CASCADE,
    model_status VARCHAR(50) NOT NULL,
    evidence_sufficient BOOLEAN NOT NULL DEFAULT FALSE,
    predicted_outcome_category VARCHAR(120) NOT NULL,
    success_probability DOUBLE PRECISION NULL,
    failure_probability DOUBLE PRECISION NULL,
    model_name VARCHAR(100) NULL,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS financial_results (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES startup_analyses(id) ON DELETE CASCADE,
    total_initial_investment DOUBLE PRECISION NULL,
    monthly_revenue DOUBLE PRECISION NULL,
    monthly_expenses DOUBLE PRECISION NULL,
    monthly_net_profit_loss DOUBLE PRECISION NULL,
    funding_gap DOUBLE PRECISION NULL,
    feasibility_status VARCHAR(100) NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS risk_assessments (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES startup_analyses(id) ON DELETE CASCADE,
    overall_risk_level VARCHAR(40) NOT NULL,
    overall_risk_score DOUBLE PRECISION NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL UNIQUE REFERENCES startup_analyses(id) ON DELETE CASCADE,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analysis_history (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL REFERENCES startup_analyses(id) ON DELETE CASCADE,
    startup_name VARCHAR(200) NOT NULL,
    industry VARCHAR(120) NOT NULL,
    stage VARCHAR(60) NOT NULL,
    readiness_score DOUBLE PRECISION NOT NULL,
    success_probability DOUBLE PRECISION NULL,
    overall_risk_level VARCHAR(40) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
