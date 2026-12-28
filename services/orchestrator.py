"""End-to-end validation orchestrator coordinating all modules, DB, and PDF generation."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from database.connection import check_db_status
from database.repository import StartupAnalysisRepository
from machine_learning.predictor import StartupSuccessPredictor
from reports.pdf_generator import generate_pdf_report
from services.ai_idea_analyzer import analyze_startup_idea_nlp
from services.competitor_analysis import analyze_competitors
from services.financial_analysis import analyze_financial_feasibility
from services.market_validation import validate_market
from services.recommendation_engine import generate_business_recommendations
from services.risk_assessment import assess_business_risks
from services.swot_analysis import generate_swot_analysis
from utils.logger import get_logger

logger = get_logger(__name__)


def compute_readiness_score(
    startup_input: dict[str, Any],
    market: dict[str, Any],
    financial: dict[str, Any],
    risk: dict[str, Any],
) -> dict[str, Any]:
    """Compute transparent 0-100 Startup Readiness Rubric Score (distinct from ML probability)."""
    breakdown: dict[str, float] = {}

    # 1. Traction & Validation (max 25)
    val_map = {"Paying Customers": 15, "Pilot / Beta Users": 11, "Waitlist / Surveys": 7, "Unvalidated": 3, "Idea Only": 2}
    traction_pts = val_map.get(startup_input["current_validation_status"], 4)
    if int(startup_input["existing_customers"]) >= 10:
        traction_pts += 10
    elif int(startup_input["existing_customers"]) > 0:
        traction_pts += 6
    breakdown["traction_and_validation_max_25"] = float(min(traction_pts, 25))

    # 2. Market Attractiveness (max 25)
    mkt_map = {"Strong": 22, "Moderate": 15, "Early / Unproven": 9}
    breakdown["market_attractiveness_max_25"] = float(mkt_map.get(market["market_attractiveness"], 10))

    # 3. Financial Clarity & Runway (max 25)
    fin_pts = 8
    if not financial["missing_inputs"]:
        fin_pts += 6
    if financial.get("estimated_monthly_profit_or_loss") is not None and financial["estimated_monthly_profit_or_loss"] >= 0:
        fin_pts += 11
    elif financial.get("runway_months") is not None and financial["runway_months"] >= 12:
        fin_pts += 9
    elif financial.get("runway_months") is not None and financial["runway_months"] >= 6:
        fin_pts += 5
    breakdown["financial_feasibility_max_25"] = float(min(fin_pts, 25))

    # 4. Team & Execution Risk Balance (max 25)
    team_pts = 8
    if float(startup_input["founder_experience_years"]) >= 3:
        team_pts += 5
    if float(startup_input["technical_expertise_rating"]) >= 4:
        team_pts += 4
    if float(startup_input["business_experience_rating"]) >= 4:
        team_pts += 4
    if risk["overall_risk_level"] in {"Low", "Medium"}:
        team_pts += 4
    breakdown["team_and_risk_balance_max_25"] = float(min(team_pts, 25))

    total = round(sum(breakdown.values()), 1)
    return {
        "score": total,
        "scale": "0-100",
        "breakdown": breakdown,
        "methodology": (
            "Transparent unweighted sum across Traction (25), Market (25), Financials (25), and Team/Risk (25). "
            "This rubric score is NOT a calibrated probability and is never substituted for ML prediction."
        ),
    }


class ValidationOrchestrator:
    """Runs the complete startup evaluation workflow."""

    def __init__(self, predictor: StartupSuccessPredictor | None = None) -> None:
        self.predictor = predictor or StartupSuccessPredictor()

    def run_full_validation(
        self,
        startup_input: dict[str, Any],
        db: Session | None = None,
        persist: bool = True,
        generate_pdf: bool = True,
    ) -> dict[str, Any]:
        logger.info("Executing full validation for startup '%s'", startup_input.get("startup_name"))

        ai_idea = analyze_startup_idea_nlp(startup_input)
        prediction = self.predictor.predict(startup_input)
        market = validate_market(startup_input)
        financial = analyze_financial_feasibility(startup_input)
        risk = assess_business_risks(startup_input, financial, market)
        competitor = analyze_competitors(startup_input)
        swot = generate_swot_analysis(startup_input, market, financial, risk)
        recommendations = generate_business_recommendations(
            startup_input, market, financial, risk, competitor, ai_idea
        )
        readiness = compute_readiness_score(startup_input, market, financial, risk)

        ml_text = (
            f"ML statistical exit-alignment estimate is {prediction['success_probability']:.1f}% ({prediction['predicted_outcome_category']})."
            if prediction.get("success_probability") is not None
            else f"ML statistical prediction status: {prediction['predicted_outcome_category']}."
        )
        final_summary = (
            f"{startup_input['startup_name']} ({startup_input['industry']}, {startup_input['current_startup_stage']}) "
            f"scored {readiness['score']}/100 on the Startup Readiness Rubric with {market['market_attractiveness']} market attractiveness, "
            f"'{financial['feasibility_status']}' financial posture, and {risk['overall_risk_level']} overall risk ({risk['overall_risk_score']}/100). "
            f"{ml_text}"
        )

        result: dict[str, Any] = {
            "analysis_id": None,
            "database_persisted": False,
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
            "startup_input": startup_input,
            "readiness_score": readiness,
            "ai_idea_analysis": ai_idea,
            "prediction": prediction,
            "market_validation": market,
            "financial_analysis": financial,
            "risk_assessment": risk,
            "competitor_analysis": competitor,
            "swot_analysis": swot,
            "recommendations": recommendations,
            "final_validation_summary": final_summary,
            "pdf_report_path": None,
        }

        if persist and db is not None:
            ok, _ = check_db_status(db.get_bind())
            if ok:
                repo = StartupAnalysisRepository(db)
                aid = repo.save_full_analysis(startup_input, result)
                if aid is not None:
                    result["analysis_id"] = aid
                    result["database_persisted"] = True

        if generate_pdf:
            try:
                pdf_path = generate_pdf_report(result)
                result["pdf_report_path"] = str(pdf_path)
                if result["analysis_id"] is not None and db is not None:
                    StartupAnalysisRepository(db).update_pdf_path(result["analysis_id"], str(pdf_path))
            except Exception as exc:  # noqa: BLE001
                logger.warning("PDF generation failed: %s", exc)

        return result
