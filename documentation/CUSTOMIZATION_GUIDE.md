# Customization Guide

Practical map showing which files to edit when adapting this project into your own version.

## 1. Change Branding & Application Name
- **Environment:** Edit `APP_NAME` and `APP_SUBTITLE` in `.env` (read by `utils/config.py`). This automatically updates Swagger docs, `/health`, and PDF report headers.
- **UI Title/Sidebar:** Edit `frontend/index.html` and `frontend/src/components/Layout.tsx`.
- **PDF Colors/Styling:** Edit `NAVY`, `BLUE`, `LIGHT_BLUE` constants in `reports/pdf_generator.py`.

## 2. Enable Live LLM Idea Critique
In `.env`, set either:
```env
LLM_PROVIDER=gemini
LLM_API_KEY=your_gemini_api_key
LLM_MODEL=gemini-2.0-flash
```
or:
```env
LLM_PROVIDER=openai_compatible
LLM_API_KEY=your_api_key
LLM_MODEL=gpt-4o-mini
LLM_BASE_URL=https://api.openai.com/v1
```
Restart the backend. `services/ai_idea_analyzer.py` will automatically switch from `unconfigured` to `completed`.

## 3. Add a New Input Field
1. `api/schemas.py` — Add field to `StartupInputSchema` with Pydantic validation.
2. `frontend/src/types/startup.ts` — Add matching property to `StartupInput`.
3. `frontend/src/pages/AnalyzeStartupPage.tsx` — Add the form input control.
4. Consume the field in whichever service needs it (`services/*.py` or `machine_learning/features.py`).
*(No DB migration is needed for extra fields because `startup_submissions.raw_input_json` stores the full JSON payload.)*

## 4. Customize Scoring Rules
- **Readiness Rubric (0–100):** `compute_readiness_score()` in `services/orchestrator.py`.
- **Risk Dimensions (8 rules):** `assess_business_risks()` in `services/risk_assessment.py`.
- **Market Attractiveness:** `validate_market()` in `services/market_validation.py`.
- **Financial Formulas & Projection Length:** `analyze_financial_feasibility()` in `services/financial_analysis.py`.
- **SWOT Logic:** `generate_swot_analysis()` in `services/swot_analysis.py`.
- **Recommendations & Priority Weights:** `generate_business_recommendations()` in `services/recommendation_engine.py`.

## 5. Add or Replace ML Models / Features
1. Edit `ML_NUMERIC_FEATURES` / `ML_CATEGORICAL_FEATURES` in `dataset/preprocess.py`.
2. Add candidate estimators to the `candidates` dict in `machine_learning/train.py`.
3. Update user-form mapping in `machine_learning/features.py`.
4. Re-run:
   ```powershell
   .\.venv\Scripts\python.exe -m dataset.preprocess
   .\.venv\Scripts\python.exe -m machine_learning.train
   ```
5. Restart the backend so `StartupSuccessPredictor` loads the updated `.joblib` bundle.

## 6. Add a New API Endpoint & Frontend Page
1. Add route function in `api/routes.py` using `@router.get(...)` or `@router.post(...)`.
2. Add typed fetch function in `frontend/src/services/api.ts`.
3. Add a React page component under `frontend/src/pages/`, register `<Route>` in `frontend/src/App.tsx`, and add a sidebar link in `frontend/src/components/Layout.tsx`.

## 7. Switch to PostgreSQL
Configure `POSTGRES_*` variables in `.env` and set `ALLOW_SQLITE_FALLBACK=false` in production so the app never silently falls back to SQLite.
