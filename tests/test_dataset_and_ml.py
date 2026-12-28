"""Tests for Crunchbase dataset preprocessing, leakage guards, and ML SHAP predictor."""

from pathlib import Path

import pandas as pd

from dataset.preprocess import (
    LEAKAGE_COLUMNS,
    ML_CATEGORICAL_FEATURES,
    ML_NUMERIC_FEATURES,
    map_outcome_category,
    parse_bounded_dates,
    parse_funding_column,
)
from machine_learning.features import map_startup_input_to_model_row
from machine_learning.predictor import StartupSuccessPredictor


def _valid_startup_input() -> dict:
    return {
        "startup_name": "FinPulse Analytics",
        "startup_idea": "Automated treasury and cash-flow forecasting AI for mid-market CFOs.",
        "industry": "Software",
        "business_category": "B2B SaaS",
        "startup_location": "San Francisco, CA",
        "country": "USA",
        "founding_year": 2023,
        "current_startup_stage": "Seed",
        "problem_statement": "Mid-market finance teams spend 20+ hours weekly reconciling cash across bank portals.",
        "proposed_solution": "Real-time API bank aggregation with rolling 13-week cash variance alerts.",
        "unique_selling_proposition": "ERP-native cash forecasting deployed in under 24 hours.",
        "target_audience": "Mid-market CFOs and Controllers",
        "customer_segment": "SMB",
        "business_model": "SaaS Subscription",
        "revenue_model": "Annual tiered subscription",
        "pricing_strategy": "$499-$1,499 per month",
        "product_description": "Cloud treasury platform with bank APIs, ERP sync, and anomaly detection.",
        "target_market": "North American SMB and Mid-Market Finance Teams",
        "estimated_market_size": 2500000000.0,
        "market_demand": "High",
        "market_growth_estimate_pct": 18.0,
        "customer_problem_severity": "High",
        "existing_competitors": "Kyriba, Trovata",
        "competitors": [],
        "competitive_advantage": "Fast self-serve ERP connector and lower mid-market price point.",
        "initial_investment": 150000.0,
        "available_capital": 450000.0,
        "expected_monthly_revenue": 25000.0,
        "expected_monthly_expenses": 45000.0,
        "funding_requirements": 750000.0,
        "estimated_cac": 1200.0,
        "expected_profit_margin_pct": 78.0,
        "expected_break_even_months": 18.0,
        "number_of_founders": 2,
        "team_size": 6,
        "founder_experience_years": 7.0,
        "technical_expertise_rating": 4.5,
        "business_experience_rating": 4.0,
        "team_skills": "Python, FinTech APIs, Enterprise B2B Sales",
        "existing_customers": 14,
        "monthly_customer_growth_pct": 12.0,
        "product_development_status": "Launched",
        "revenue_generated": 120000.0,
        "customer_retention_info": "94% net dollar retention",
        "current_validation_status": "Paying Customers",
    }


def test_preprocessing_guards():
    parsed_fund = parse_funding_column(pd.Series([" 17,50,000 ", " -   ", "50,000"]))
    assert parsed_fund.iloc[0] == 1750000.0
    assert pd.isna(parsed_fund.iloc[1])

    parsed_dt, invalid_cnt = parse_bounded_dates(pd.Series(["0001-05-14", "2012-06-01"]))
    assert invalid_cnt == 1
    assert pd.isna(parsed_dt.iloc[0])

    assert map_outcome_category("acquired") == "successful"
    assert map_outcome_category("closed") == "failed_closed"
    assert map_outcome_category("operating") == "active_unknown"
    assert set(ML_NUMERIC_FEATURES + ML_CATEGORICAL_FEATURES).isdisjoint(set(LEAKAGE_COLUMNS))


def test_trained_predictor_and_insufficient_evidence_guard():
    predictor = StartupSuccessPredictor()
    assert predictor.is_ready

    # Full evidence input yields calibrated probability + SHAP factors
    res = predictor.predict(_valid_startup_input())
    assert res["model_status"] == "ready"
    assert res["evidence_sufficient"] is True
    assert 0.0 <= res["success_probability"] <= 100.0
    assert round(res["success_probability"] + res["failure_probability"], 1) == 100.0
    assert len(res["important_factors"]) > 0

    # Sparse input without capital/funding triggers insufficient_evidence guard
    sparse = _valid_startup_input()
    sparse["initial_investment"] = None
    sparse["available_capital"] = None
    df, meta = map_startup_input_to_model_row(sparse)
    assert meta["evidence_sufficient"] is False
    sparse_res = predictor.predict(sparse)
    assert sparse_res["model_status"] == "insufficient_evidence"
    assert sparse_res["success_probability"] is None


def test_missing_artifact_never_fabricates(tmp_path: Path):
    pred = StartupSuccessPredictor(model_path=tmp_path / "none.joblib", metadata_path=tmp_path / "none.json")
    assert not pred.is_ready
    out = pred.predict(_valid_startup_input())
    assert out["model_status"] == "not_trained"
    assert out["success_probability"] is None
