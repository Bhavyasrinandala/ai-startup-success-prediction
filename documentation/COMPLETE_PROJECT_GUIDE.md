# Complete Project Guide

## Overview
**AI Startup Success Prediction and Validation System** is an end-to-end full-stack platform for evaluating startup concepts using:
- **Calibrated Machine Learning** (XGBoost selected among 5 classifiers, isotonic calibration, SHAP explainability) trained on the historical Crunchbase Startup Investments snapshot (`investments_VC.csv`).
- **Deterministic Business Diagnostics** across market validation, financial feasibility, 8-dimension risk assessment, competitor analysis, SWOT analysis, and prioritized phased recommendations.
- **Optional LLM Idea Critique** (OpenAI-compatible or Gemini APIs when configured in `.env`; gracefully degrades without fabricating insights when unconfigured).
- **Relational Persistence** (PostgreSQL primary with automatic SQLite fallback for local development).
- **Branded PDF Reporting** generated with ReportLab.

## Directory Breakdown
| Folder / File | Purpose |
| :--- | :--- |
| `backend/` | FastAPI entrypoint (`main.py`), CORS middleware, lifespan DB initialization, and global exception handling. |
| `api/` | Pydantic v2 validation schemas (`schemas.py`) and all REST endpoints (`routes.py`). |
| `database/` | SQLAlchemy ORM engine (`connection.py`), 7 normalized tables (`models.py`), CRUD repository (`repository.py`), PostgreSQL DDL (`schema.sql`), and standalone init script (`init_db.py`). |
| `dataset/` | Raw dataset downloader (`acquire.py`), cleaning/leakage-control pipeline (`preprocess.py`), and EDA chart + quality report generator (`eda.py`). |
| `machine_learning/` | Form-to-ML feature mapper (`features.py`), 5-model trainer/calibrator/SHAP builder (`train.py`), and Joblib predictor (`predictor.py`). |
| `models/` | Saved Joblib artifacts (`startup_success_model.joblib`, `data_preprocessor.joblib`) and metrics JSON (`model_evaluation.json`). |
| `services/` | Core analysis engines: `ai_idea_analyzer.py`, `market_validation.py`, `financial_analysis.py`, `risk_assessment.py`, `competitor_analysis.py`, `swot_analysis.py`, `recommendation_engine.py`, and `orchestrator.py`. |
| `reports/` | ReportLab PDF builder (`pdf_generator.py`), EDA outputs (`reports/eda/`), and generated PDFs (`reports/generated/`). |
| `frontend/` | React 19 + Vite 6 + TypeScript + Tailwind CSS + Recharts + Lucide React + React Router 7 SPA. |
| `tests/` | Automated pytest suite covering dataset/ML, services/PDF, and API/DB end-to-end flows. |
| `utils/` | Pydantic settings loader (`config.py`), formatting/sanitization helpers (`helpers.py`), and logging (`logger.py`). |
| `scripts/` | PowerShell shortcuts (`start_backend.ps1`, `start_frontend.ps1`). |
| `documentation/` | Guides, UML diagrams, dataset quality report, presentation notes, and testing report. |

## End-to-End Execution Flow
1. User enters Sections A–F in the React form (`/analyze`).
2. Frontend calls `POST /analyze-startup` via `frontend/src/services/api.ts`.
3. `api/routes.py` validates the payload with `StartupInputSchema` (Pydantic v2).
4. `ValidationOrchestrator` (`services/orchestrator.py`) invokes:
   - `analyze_startup_idea_nlp` (optional LLM)
   - `StartupSuccessPredictor.predict` (calibrated XGBoost + local SHAP)
   - `validate_market`
   - `analyze_financial_feasibility`
   - `assess_business_risks` (8 dimensions)
   - `analyze_competitors`
   - `generate_swot_analysis`
   - `generate_business_recommendations`
   - `compute_readiness_score` (0–100 deterministic rubric, kept distinct from ML probability)
5. `StartupAnalysisRepository` persists the submission and all child results in 7 normalized tables.
6. `generate_pdf_report` writes a multi-section ReportLab PDF to `reports/generated/`.
7. The JSON response populates `/results` and all individual module pages in React.

## Running Locally (Windows PowerShell)
```powershell
# Activate virtual environment
cd C:\Users\gellu\OneDrive\Desktop\ai-startup-success-prediction
.\.venv\Scripts\Activate.ps1

# First-time data & ML pipeline (already run locally)
python -m database.init_db
python -m dataset.acquire
python -m dataset.preprocess
python -m dataset.eda
python -m machine_learning.train

# Terminal 1: Backend (use --port 8001 if port 8000 is occupied)
.\.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Frontend
npm.cmd --prefix frontend run dev
```
If running the backend on port `8001`, start the frontend with:
```powershell
$env:VITE_API_BASE_URL='http://127.0.0.1:8001'
npm.cmd --prefix frontend run dev
```
