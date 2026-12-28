"""Tests for financial math, risk scoring, competitor/SWOT/recommendations, and PDF output."""

from pathlib import Path

import pytest

from reports.pdf_generator import generate_pdf_report
from services.orchestrator import ValidationOrchestrator
from tests.test_dataset_and_ml import _valid_startup_input


def test_financial_risk_swot_and_pdf_generation(tmp_path: Path):
    inp = _valid_startup_input()
    orch = ValidationOrchestrator()
    res = orch.run_full_validation(inp, db=None, persist=False, generate_pdf=False)

    fin = res["financial_analysis"]
    # monthly_rev 25k - monthly_exp 45k = -20k net monthly burn; available 450k / 20k = 22.5 mo
    assert fin["estimated_monthly_profit_or_loss"] == pytest.approx(-20000.0)
    assert fin["runway_months"] == pytest.approx(22.5)
    # funding_req 750k - available 450k = 300k funding gap
    assert fin["funding_gap"] == pytest.approx(300000.0)
    assert len(fin["monthly_projection"]) == 12

    risk = res["risk_assessment"]
    assert len(risk["risk_dimensions"]) == 8
    assert 0 <= risk["overall_risk_score"] <= 100

    swot = res["swot_analysis"]
    assert len(swot["strengths"]) >= 3
    assert len(swot["actionable_strategies"]) == 4

    # AI analyzer must report unconfigured cleanly when no LLM_API_KEY is set
    assert res["ai_idea_analysis"]["ai_status"] == "unconfigured"

    # Competitor analyzer must never invent pricing
    comp = res["competitor_analysis"]
    assert comp["competitor_count"] == 2
    assert all(c["pricing"] == "Not Verified" for c in comp["competitors"])

    pdf_path = generate_pdf_report(res, output_dir=tmp_path)
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 2000
