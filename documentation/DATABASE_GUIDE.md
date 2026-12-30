# Database Guide

## Dual-Backend Strategy
Defined in `database/connection.py`:
1. **Primary:** PostgreSQL (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, or `DATABASE_URL`).
2. **Local Fallback:** SQLite (`database/local_startup_validation.db`) automatically activated when PostgreSQL is unreachable and `ALLOW_SQLITE_FALLBACK=true`.

You can check which backend is active via `GET /health` (`database_backend`: `"postgresql"` or `"sqlite_fallback"`).

## Entity Relationship Diagram
```mermaid
erDiagram
    startup_submissions ||--o{ startup_analyses : "1:N"
    startup_analyses ||--o| prediction_results : "1:1"
    startup_analyses ||--o| financial_results : "1:1"
    startup_analyses ||--o| risk_assessments : "1:1"
    startup_analyses ||--o| recommendations : "1:1"
    startup_analyses ||--o{ analysis_history : "1:N"
```

## Tables (7 Normalized Entities)
| Table | Key Columns | Purpose |
| :--- | :--- | :--- |
| `startup_submissions` | `id`, `startup_name`, `industry`, `country`, `current_startup_stage`, `raw_input_json`, `created_at` | Stores the full Sections A–F user input payload. |
| `startup_analyses` | `id`, `submission_id` (FK), `readiness_score`, `market_attractiveness`, `ai_idea_summary_json`, `market_analysis_json`, `competitor_analysis_json`, `swot_analysis_json`, `pdf_report_path` | Master analysis record linking all module outputs. |
| `prediction_results` | `id`, `analysis_id` (FK, unique), `model_status`, `evidence_sufficient`, `predicted_outcome_category`, `success_probability`, `failure_probability`, `model_name`, `payload_json` | ML prediction, calibration info, and SHAP contributions. |
| `financial_results` | `id`, `analysis_id` (FK, unique), `total_initial_investment`, `monthly_revenue`, `monthly_expenses`, `monthly_net_profit_loss`, `funding_gap`, `feasibility_status`, `payload_json` | Core financial calculations and 12-month projection series. |
| `risk_assessments` | `id`, `analysis_id` (FK, unique), `overall_risk_level`, `overall_risk_score`, `payload_json` | Aggregate and per-dimension scores across 8 risk domains. |
| `recommendations` | `id`, `analysis_id` (FK, unique), `payload_json` | Prioritized recommendations and phased action plan. |
| `analysis_history` | `id`, `analysis_id` (FK), `startup_name`, `industry`, `stage`, `readiness_score`, `success_probability`, `overall_risk_level`, `created_at` | Indexed summary table for fast `/analysis-history` queries. |

## Operations
- **Initialize tables:** `python -m database.init_db` (also runs automatically on FastAPI startup).
- **PostgreSQL DDL:** `database/schema.sql` mirrors the SQLAlchemy ORM definitions.
- **Repository CRUD (`database/repository.py`):**
  - `save_full_analysis()` — Transactional insert across all 7 tables (rolls back on error).
  - `list_history(limit=100)` — Ordered newest first with `joinedload`.
  - `get_analysis_detail(analysis_id)` — Reconstructs the complete analysis JSON.
  - `update_pdf_path(analysis_id, pdf_path)` — Updates the generated PDF path.
  - `delete_analysis(analysis_id)` — Deletes the parent `StartupSubmission`, cascading cleanly to child rows.

## Switching to PostgreSQL Later
1. Install and start PostgreSQL locally.
2. Create database `startup_validation_db`.
3. Update `.env` with `POSTGRES_PASSWORD` (and optionally set `ALLOW_SQLITE_FALLBACK=false`).
4. Run `python -m database.init_db` (or run `database/schema.sql`).
5. Restart the FastAPI server and confirm `database_backend: "postgresql"` on `/health`.
