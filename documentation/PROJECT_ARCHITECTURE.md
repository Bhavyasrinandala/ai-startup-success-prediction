# Project Architecture

## High-Level System Diagram
```mermaid
flowchart LR
    UI["React 19 + Vite Frontend<br/>(localhost:5173)"] -->|JSON / REST<br/>(/api proxy or VITE_API_BASE_URL)| API["FastAPI Backend<br/>(127.0.0.1:8000 / 8001)"]
    API --> ORCH["ValidationOrchestrator<br/>(services/orchestrator.py)"]
    ORCH --> ML["StartupSuccessPredictor<br/>(XGBoost + Calibrator + SHAP)"]
    ORCH --> SRV["Domain Services<br/>(NLP, Market, Financial, Risk, Competitor, SWOT, Recs)"]
    ORCH --> PDF["ReportLab PDF Generator<br/>(reports/pdf_generator.py)"]
    ORCH --> REPO["StartupAnalysisRepository<br/>(database/repository.py)"]
    REPO --> DB[("PostgreSQL Primary<br/>or SQLite Fallback")]
    ML --> ART["models/*.joblib<br/>model_evaluation.json"]
```

## Layer Responsibilities

### 1. Presentation Layer (`frontend/`)
- **Routing:** `react-router-dom` v7 (`/` Home, `/analyze`, `/results`, `/prediction`, `/market`, `/financials`, `/risks`, `/competitors`, `/swot`, `/recommendations`, `/history`, `/reports`, `/about`).
- **State:** `App.tsx` holds `health`, `history`, `latestResult`, and `darkMode`, passing them into page components.
- **API Client:** `src/services/api.ts` resolves `VITE_API_BASE_URL` or defaults to `/api`, which `vite.config.ts` proxies to `http://127.0.0.1:8000` (stripping the `/api` prefix).
- **Charts:** `recharts` renders probability bars, 12-month financial projections, risk radar/bar charts, and SHAP factor bars.

### 2. API & Transport Layer (`backend/` & `api/`)
- `backend/main.py` wires CORS origins from `.env`, runs `init_database()` in the FastAPI `lifespan`, registers the router from `api/routes.py`, and provides a global 500 JSON handler.
- `api/schemas.py` enforces strict Pydantic v2 constraints (`min_length`, `ge`, `le`, `gt`, `Literal` enums) so invalid inputs return HTTP `422` before entering any business logic.

### 3. Orchestration & Business Logic Layer (`services/`)
- `orchestrator.py` coordinates all 8 analytical engines and computes the transparent 0–100 `Readiness Score` (Traction 25 + Market 25 + Financials 25 + Team/Risk 25).
- Strict **no-fabrication design**:
  - `ai_idea_analyzer.py` returns `ai_status: "unconfigured"` when no `LLM_API_KEY` is set.
  - `competitor_analysis.py` never invents competitor names, pricing, or market shares.
  - `financial_analysis.py` leaves derived metrics as `None` when required inputs are missing.

### 4. Machine Learning Layer (`dataset/` & `machine_learning/`)
- Offline pipeline: `acquire.py` → `preprocess.py` → `eda.py` → `train.py`.
- Online inference: `StartupSuccessPredictor` loads `models/startup_success_model.joblib` once at module import (`api/routes.py`).
- Guardrail: If key profile/funding signals are missing, `map_startup_input_to_model_row` flags `evidence_sufficient = False` and the predictor returns `model_status: "insufficient_evidence"` with `success_probability: None`.

### 5. Persistence Layer (`database/`)
- `connection.py` attempts PostgreSQL first (`connect_timeout=1`). If unreachable and `ALLOW_SQLITE_FALLBACK=true`, it transparently initializes `database/local_startup_validation.db`.
- `models.py` defines 7 relational tables with `ON DELETE CASCADE` foreign keys.

### 6. Configuration (`utils/config.py`)
- Uses `pydantic-settings` to read `.env` from the repository root with sensible defaults and cached singleton access (`get_settings()`).
