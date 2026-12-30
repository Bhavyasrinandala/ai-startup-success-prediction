# API Documentation

Interactive OpenAPI / Swagger docs are served live by FastAPI at:
- **Swagger UI:** `http://127.0.0.1:8000/docs` (or `:8001/docs` if port 8000 is busy)
- **OpenAPI JSON:** `http://127.0.0.1:8000/openapi.json`

## Endpoints Overview (13 Routes)

| Method | Path | Tag | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | System | Application name, subtitle, links to `/docs` and `/health`. |
| `GET` | `/health` | System | API status, DB connectivity & backend dialect, ML model readiness, LLM configuration. |
| `GET` | `/ml/evaluation` | Machine Learning | Model comparison metrics, global SHAP importances, dataset metadata, EDA chart filenames. |
| `POST` | `/analyze-startup` | Validation Workflow | Full end-to-end validation, ML + SHAP, DB save, and PDF generation. |
| `POST` | `/predict-success` | Modules | ML prediction + calibration metadata + local/global SHAP only. |
| `POST` | `/validate-market` | Modules | Market attractiveness, problem-solution fit, and validation experiments. |
| `POST` | `/analyze-financials` | Modules | Financial calculations, runway, funding gap, break-even, 12-month projection. |
| `POST` | `/analyze-risks` | Modules | 8-dimension risk scoring with exact scoring basis per dimension. |
| `POST` | `/analyze-competitors` | Modules | Structured/named competitor summary without fabricated pricing. |
| `POST` | `/generate-recommendations` | Modules | Prioritized recommendations across domains + 3-phase action plan. |
| `GET` | `/analysis-history?limit=100` | History & Reports | Saved analyses ordered newest first (`limit` 1–500). |
| `GET` | `/analysis/{analysis_id}` | History & Reports | Full reconstructed validation payload for a saved analysis. |
| `DELETE` | `/analysis/{analysis_id}` | History & Reports | Deletes submission and cascades across all child records. |
| `GET` | `/analysis/{analysis_id}/pdf` | History & Reports | Downloads the ReportLab PDF (regenerates automatically if missing on disk). |

## Input Schema (`StartupInputSchema`)
All `POST` analysis endpoints accept the same Sections A–F JSON payload (`api/schemas.py`):
- **Section A (Basic):** `startup_name`, `startup_idea`, `industry`, `business_category`, `startup_location`, `country`, `founding_year` (optional, 1950–2035), `current_startup_stage`.
- **Section B (Business Model):** `problem_statement`, `proposed_solution`, `unique_selling_proposition`, `target_audience`, `customer_segment`, `business_model`, `revenue_model`, `pricing_strategy`, `product_description`.
- **Section C (Market):** `target_market`, `estimated_market_size` (optional, >0), `market_demand`, `market_growth_estimate_pct` (optional), `customer_problem_severity`, `existing_competitors` (optional), `competitors` (list of `CompetitorEntry`), `competitive_advantage`.
- **Section D (Financials, all optional):** `initial_investment`, `available_capital`, `expected_monthly_revenue`, `expected_monthly_expenses`, `funding_requirements`, `estimated_cac`, `expected_profit_margin_pct`, `expected_break_even_months`.
- **Section E (Team):** `number_of_founders`, `team_size`, `founder_experience_years`, `technical_expertise_rating` (1–5), `business_experience_rating` (1–5), `team_skills`.
- **Section F (Traction):** `existing_customers`, `monthly_customer_growth_pct` (optional), `product_development_status`, `revenue_generated` (optional), `customer_retention_info` (optional), `current_validation_status`.

Invalid payloads return HTTP `422 Unprocessable Entity` with structured Pydantic error details.

## Example Request (PowerShell)
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/ml/evaluation" | ConvertTo-Json -Depth 4
```
