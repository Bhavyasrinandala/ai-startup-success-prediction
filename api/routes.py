"""FastAPI REST endpoints implementing the full startup validation workflow."""

from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from api.schemas import HealthResponse, StartupInputSchema
from database.connection import ACTIVE_DB_BACKEND, check_db_status, get_db
from database.repository import StartupAnalysisRepository
from machine_learning.predictor import StartupSuccessPredictor
from reports.pdf_generator import generate_pdf_report
from services.ai_idea_analyzer import analyze_startup_idea_nlp
from services.competitor_analysis import analyze_competitors
from services.financial_analysis import analyze_financial_feasibility
from services.market_validation import validate_market
from services.orchestrator import ValidationOrchestrator
from services.recommendation_engine import generate_business_recommendations
from services.risk_assessment import assess_business_risks
from utils.config import PROJECT_ROOT, get_settings
from utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

_predictor = StartupSuccessPredictor()
_orchestrator = ValidationOrchestrator(predictor=_predictor)


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Return API, database, ML model, and LLM configuration status."""
    settings = get_settings()
    db_ok, db_msg = check_db_status()
    llm_ok = settings.LLM_PROVIDER.strip().lower() not in {"", "none"} and bool(settings.LLM_API_KEY.strip())
    return HealthResponse(
        status="ok",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        database_connected=db_ok,
        database_backend=ACTIVE_DB_BACKEND,
        database_status=db_msg,
        ml_model_ready=_predictor.is_ready,
        llm_provider=settings.LLM_PROVIDER,
        llm_configured=llm_ok,
    )


@router.get("/ml/evaluation", tags=["Machine Learning"])
def get_ml_evaluation() -> dict[str, Any]:
    """Return real ML model comparison metrics, SHAP global importances, and dataset info."""
    if not _predictor.is_ready:
        raise HTTPException(status_code=503, detail="ML model is not trained yet.")
    eda_dir = PROJECT_ROOT / "reports" / "eda"
    eda_charts = (
        sorted([f.name for f in eda_dir.glob("*.png")])
        if eda_dir.exists()
        else []
    )
    return {
        "model_ready": True,
        "evaluation": _predictor.metadata,
        "eda_charts": eda_charts,
    }


@router.post("/analyze-startup", tags=["Validation Workflow"])
def analyze_startup(
    payload: StartupInputSchema,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Execute complete end-to-end startup prediction, validation, DB save, and PDF generation."""
    return _orchestrator.run_full_validation(
        startup_input=payload.model_dump(),
        db=db,
        persist=True,
        generate_pdf=True,
    )


@router.post("/predict-success", tags=["Modules"])
def predict_success(payload: StartupInputSchema) -> dict[str, Any]:
    """Run statistical ML startup prediction and SHAP explanation only."""
    return _predictor.predict(payload.model_dump())


@router.post("/validate-market", tags=["Modules"])
def validate_market_endpoint(payload: StartupInputSchema) -> dict[str, Any]:
    """Run Market Validation module."""
    return validate_market(payload.model_dump())


@router.post("/analyze-financials", tags=["Modules"])
def analyze_financials_endpoint(payload: StartupInputSchema) -> dict[str, Any]:
    """Run Financial Feasibility module."""
    return analyze_financial_feasibility(payload.model_dump())


@router.post("/analyze-risks", tags=["Modules"])
def analyze_risks_endpoint(payload: StartupInputSchema) -> dict[str, Any]:
    """Run 8-dimension Business Risk Assessment module."""
    inp = payload.model_dump()
    mkt = validate_market(inp)
    fin = analyze_financial_feasibility(inp)
    return assess_business_risks(inp, fin, mkt)


@router.post("/analyze-competitors", tags=["Modules"])
def analyze_competitors_endpoint(payload: StartupInputSchema) -> dict[str, Any]:
    """Run Competitor Analysis module."""
    return analyze_competitors(payload.model_dump())


@router.post("/generate-recommendations", tags=["Modules"])
def generate_recommendations_endpoint(payload: StartupInputSchema) -> dict[str, Any]:
    """Run AI Business Recommendation Engine."""
    inp = payload.model_dump()
    ai_idea = analyze_startup_idea_nlp(inp)
    mkt = validate_market(inp)
    fin = analyze_financial_feasibility(inp)
    risk = assess_business_risks(inp, fin, mkt)
    comp = analyze_competitors(inp)
    return generate_business_recommendations(inp, mkt, fin, risk, comp, ai_idea)


@router.get("/analysis-history", tags=["History & Reports"])
def list_analysis_history(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List saved startup analyses ordered newest first."""
    ok, status = check_db_status(db.get_bind())
    if not ok:
        raise HTTPException(status_code=503, detail=f"Database unavailable: {status}")
    return StartupAnalysisRepository(db).list_history(limit=limit)


@router.get("/analysis/{analysis_id}", tags=["History & Reports"])
def get_analysis_by_id(
    analysis_id: int,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Retrieve full historical analysis details."""
    record = StartupAnalysisRepository(db).get_analysis_detail(analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Analysis ID {analysis_id} not found.")
    return record


@router.delete("/analysis/{analysis_id}", tags=["History & Reports"])
def delete_analysis_by_id(
    analysis_id: int,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Delete a saved analysis record."""
    deleted = StartupAnalysisRepository(db).delete_analysis(analysis_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Analysis ID {analysis_id} not found.")
    return {"deleted": True, "analysis_id": analysis_id}


@router.get("/analysis/{analysis_id}/pdf", tags=["History & Reports"])
def download_analysis_pdf(
    analysis_id: int,
    db: Session = Depends(get_db),
) -> FileResponse:
    """Download (or regenerate if missing) the PDF report for a saved analysis."""
    repo = StartupAnalysisRepository(db)
    record = repo.get_analysis_detail(analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Analysis ID {analysis_id} not found.")

    pdf_path_str = record.get("pdf_report_path")
    pdf_path = Path(pdf_path_str) if pdf_path_str else None
    if pdf_path is None or not pdf_path.exists():
        pdf_path = generate_pdf_report(record)
        repo.update_pdf_path(analysis_id, str(pdf_path))

    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=pdf_path.name,
    )
