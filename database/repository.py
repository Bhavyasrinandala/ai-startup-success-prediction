"""Database repository for saving, listing, retrieving, and deleting analyses."""

import json
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import desc, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from database.models import (
    AnalysisHistory,
    FinancialResultRecord,
    PredictionResultRecord,
    RecommendationRecord,
    RiskAssessmentRecord,
    StartupAnalysis,
    StartupSubmission,
)
from utils.logger import get_logger

logger = get_logger(__name__)


class StartupAnalysisRepository:
    """Transactional CRUD repository for startup validation analyses."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def save_full_analysis(
        self,
        startup_input: dict[str, Any],
        result: dict[str, Any],
    ) -> Optional[int]:
        """Persist startup submission and all normalized analysis child records."""
        try:
            submission = StartupSubmission(
                startup_name=startup_input["startup_name"],
                startup_idea=startup_input["startup_idea"],
                industry=startup_input["industry"],
                business_category=startup_input["business_category"],
                startup_location=startup_input["startup_location"],
                country=startup_input["country"],
                founding_year=startup_input.get("founding_year"),
                current_startup_stage=startup_input["current_startup_stage"],
                raw_input_json=json.dumps(startup_input, default=str),
            )
            self.db.add(submission)
            self.db.flush()

            pred = result["prediction"]
            fin = result["financial_analysis"]
            risk = result["risk_assessment"]
            mkt = result["market_validation"]

            analysis = StartupAnalysis(
                submission_id=submission.id,
                readiness_score=float(result["readiness_score"]["score"]),
                market_attractiveness=str(mkt["market_attractiveness"]),
                ai_idea_summary_json=json.dumps(result["ai_idea_analysis"], default=str),
                market_analysis_json=json.dumps(mkt, default=str),
                competitor_analysis_json=json.dumps(result["competitor_analysis"], default=str),
                swot_analysis_json=json.dumps(result["swot_analysis"], default=str),
                validation_summary=str(result["final_validation_summary"]),
                pdf_report_path=result.get("pdf_report_path"),
            )
            self.db.add(analysis)
            self.db.flush()

            self.db.add(
                PredictionResultRecord(
                    analysis_id=analysis.id,
                    model_status=pred["model_status"],
                    evidence_sufficient=bool(pred.get("evidence_sufficient", False)),
                    predicted_outcome_category=pred["predicted_outcome_category"],
                    success_probability=pred.get("success_probability"),
                    failure_probability=pred.get("failure_probability"),
                    model_name=pred.get("model_name"),
                    payload_json=json.dumps(pred, default=str),
                )
            )
            self.db.add(
                FinancialResultRecord(
                    analysis_id=analysis.id,
                    total_initial_investment=fin.get("total_initial_investment"),
                    monthly_revenue=fin.get("monthly_revenue"),
                    monthly_expenses=fin.get("monthly_operating_expenses"),
                    monthly_net_profit_loss=fin.get("estimated_monthly_profit_or_loss"),
                    funding_gap=fin.get("funding_gap"),
                    feasibility_status=fin["feasibility_status"],
                    payload_json=json.dumps(fin, default=str),
                )
            )
            self.db.add(
                RiskAssessmentRecord(
                    analysis_id=analysis.id,
                    overall_risk_level=risk["overall_risk_level"],
                    overall_risk_score=float(risk["overall_risk_score"]),
                    payload_json=json.dumps(risk, default=str),
                )
            )
            self.db.add(
                RecommendationRecord(
                    analysis_id=analysis.id,
                    payload_json=json.dumps(result["recommendations"], default=str),
                )
            )
            self.db.add(
                AnalysisHistory(
                    analysis_id=analysis.id,
                    startup_name=startup_input["startup_name"],
                    industry=startup_input["industry"],
                    stage=startup_input["current_startup_stage"],
                    readiness_score=float(result["readiness_score"]["score"]),
                    success_probability=pred.get("success_probability"),
                    overall_risk_level=risk["overall_risk_level"],
                )
            )

            self.db.commit()
            self.db.refresh(analysis)
            return analysis.id
        except SQLAlchemyError as exc:
            self.db.rollback()
            logger.error("Failed persisting analysis to DB: %s", exc)
            return None

    def update_pdf_path(self, analysis_id: int, pdf_path: str) -> None:
        """Update stored PDF path for an existing analysis record."""
        try:
            row = self.db.get(StartupAnalysis, analysis_id)
            if row:
                row.pdf_report_path = pdf_path
                self.db.commit()
        except SQLAlchemyError as exc:
            self.db.rollback()
            logger.warning("Could not update PDF path for analysis %d: %s", analysis_id, exc)

    def list_history(self, limit: int = 100) -> list[dict[str, Any]]:
        """List historical analyses ordered newest first."""
        stmt = (
            select(AnalysisHistory)
            .options(joinedload(AnalysisHistory.analysis))
            .order_by(desc(AnalysisHistory.created_at))
            .limit(limit)
        )
        rows = self.db.scalars(stmt).all()
        return [
            {
                "analysis_id": r.analysis_id,
                "startup_name": r.startup_name,
                "industry": r.industry,
                "stage": r.stage,
                "readiness_score": r.readiness_score,
                "success_probability": r.success_probability,
                "overall_risk_level": r.overall_risk_level,
                "market_attractiveness": r.analysis.market_attractiveness if r.analysis else "N/A",
                "has_pdf_report": bool(r.analysis and r.analysis.pdf_report_path and Path(r.analysis.pdf_report_path).exists()),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]

    def get_analysis_detail(self, analysis_id: int) -> Optional[dict[str, Any]]:
        """Reconstruct complete analysis payload by analysis_id."""
        stmt = (
            select(StartupAnalysis)
            .options(
                joinedload(StartupAnalysis.submission),
                joinedload(StartupAnalysis.prediction),
                joinedload(StartupAnalysis.financial),
                joinedload(StartupAnalysis.risk),
                joinedload(StartupAnalysis.recommendation_record),
            )
            .where(StartupAnalysis.id == analysis_id)
        )
        row = self.db.scalars(stmt).first()
        if row is None:
            return None

        return {
            "analysis_id": row.id,
            "database_persisted": True,
            "analyzed_at": row.created_at.isoformat() if row.created_at else None,
            "startup_input": json.loads(row.submission.raw_input_json),
            "readiness_score": {
                "score": row.readiness_score,
                "methodology": "Weighted deterministic rubric across traction, financial clarity, market evidence, and team balance (distinct from ML calibrated probability).",
            },
            "ai_idea_analysis": json.loads(row.ai_idea_summary_json),
            "prediction": json.loads(row.prediction.payload_json) if row.prediction else {},
            "market_validation": json.loads(row.market_analysis_json),
            "financial_analysis": json.loads(row.financial.payload_json) if row.financial else {},
            "risk_assessment": json.loads(row.risk.payload_json) if row.risk else {},
            "competitor_analysis": json.loads(row.competitor_analysis_json),
            "swot_analysis": json.loads(row.swot_analysis_json),
            "recommendations": json.loads(row.recommendation_record.payload_json) if row.recommendation_record else {},
            "final_validation_summary": row.validation_summary,
            "pdf_report_path": row.pdf_report_path,
        }

    def delete_analysis(self, analysis_id: int) -> bool:
        """Delete an analysis and its linked submission/child records."""
        row = self.db.get(StartupAnalysis, analysis_id)
        if row is None:
            return False
        submission = row.submission
        self.db.delete(submission if submission is not None else row)
        self.db.commit()
        return True
