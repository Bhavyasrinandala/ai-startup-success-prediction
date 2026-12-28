# AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM

**AI-Powered Business Intelligence, Startup Evaluation and Predictive Analytics Platform.**

An end-to-end full-stack web application enabling founders, students, and venture analysts to evaluate startup ideas using calibrated machine learning (Scikit-learn, XGBoost, SHAP), financial feasibility math, market & competitor diagnostics, 8-dimension risk scoring, SWOT analysis, phased action recommendations, PostgreSQL/SQLite persistence, and downloadable ReportLab PDF reports.

## Architecture & Folder Structure
- `frontend/` — React.js + Vite + TypeScript + Tailwind CSS + Recharts + Lucide React + React Router
- `backend/` — FastAPI app entrypoint (`backend/main.py`), CORS, lifespan DB init, exception handling
- `api/` — Pydantic v2 schemas (`api/schemas.py`) and REST endpoints (`api/routes.py`)
- `dataset/` — Crunchbase dataset acquisition (`acquire.py`), cleaning/leakage controls (`preprocess.py`), EDA & quality report (`eda.py`)
- `machine_learning/` — Feature mapping (`features.py`), 5-model training + calibration + SHAP (`train.py`), Joblib predictor (`predictor.py`)
- `database/` — SQLAlchemy ORM (`models.py`), PostgreSQL + SQLite fallback (`connection.py`), repository (`repository.py`), DDL (`schema.sql`), `init_db.py`
- `models/` — Persisted Joblib pipeline (`startup_success_model.joblib`), preprocessor (`data_preprocessor.joblib`), evaluation JSON (`model_evaluation.json`)
- `services/` — AI idea analyzer, Market validation, Financial feasibility, Risk assessment, Competitor analysis, SWOT, Recommendation engine, Orchestrator
- `reports/` — ReportLab PDF generator (`pdf_generator.py`), EDA charts (`reports/eda/`), generated PDFs (`reports/generated/`)
- `tests/` — Automated pytest suite (`test_dataset_and_ml.py`, `test_services_and_pdf.py`, `test_api_and_db.py`)
- `documentation/` — `UML_DIAGRAMS.md`, `DATASET_QUALITY_REPORT.md`, `PRESENTATION.md`, `DEPLOYMENT_GUIDE.md`, `PROGRESS_CHECKLIST.md`
- `scripts/` — Windows PowerShell startup scripts

## Quick Start (Windows VS Code Terminal)

### 1. Python Setup & Environment
```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
```

### 2. Frontend Setup
```powershell
npm.cmd --prefix frontend install
```

### 3. Dataset, EDA & ML Training (Already Run or Reproducible Anytime)
```powershell
python -m dataset.acquire
python -m dataset.preprocess
python -m dataset.eda
python -m machine_learning.train
```

### 4. Start Backend (Terminal 1) & Frontend (Terminal 2)
```powershell
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
```powershell
npm.cmd --prefix frontend run dev
```
Open `http://localhost:5173` in your browser (FastAPI Swagger docs at `http://127.0.0.1:8000/docs`).

### 5. Run Automated Tests & Frontend Build
```powershell
pytest -v
npm.cmd --prefix frontend run build
```


cd ..; uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
