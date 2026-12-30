# Testing Report

Date: 2026-12-30  
Environment: Windows 11 64-bit | Python 3.14.0 (`.venv`) | Node.js v24.11.1 | npm 11.6.2 | SQLite fallback (`database/local_startup_validation.db`)

## 1. Automated Test Suite (`pytest -v`)
Command: `.\.venv\Scripts\pytest.exe -v`  
Result: **6 passed, 1 warning in 5.49s**

| Test | Status |
| :--- | :---: |
| `tests/test_api_and_db.py::test_full_api_workflow_history_and_pdf` | PASSED |
| `tests/test_api_and_db.py::test_validation_error_on_invalid_input` | PASSED |
| `tests/test_dataset_and_ml.py::test_preprocessing_guards` | PASSED |
| `tests/test_dataset_and_ml.py::test_trained_predictor_and_insufficient_evidence_guard` | PASSED |
| `tests/test_dataset_and_ml.py::test_missing_artifact_never_fabricates` | PASSED |
| `tests/test_services_and_pdf.py::test_financial_risk_swot_and_pdf_generation` | PASSED |

Warning (non-blocking): `StarletteDeprecationWarning` inside `fastapi/testclient.py` suggesting `httpx2` instead of `httpx`.

## 2. Frontend Production Build
Command: `npm.cmd --prefix frontend run build`  
Result: **PASSED in 5.30s** (`tsc -b && vite build`)
- `dist/index.html` — 0.50 kB
- `dist/assets/index-Ct-8nV5s.css` — 20.41 kB
- `dist/assets/index-D58RTcgH.js` — 777.90 kB (non-blocking >500 kB chunk-size advisory)

## 3. Live API & Edge-Case Verification (`http://127.0.0.1:8001`)
*(Port `8000` was already occupied by an unrelated local process, PID `2620`; backend was verified on port `8001`.)*

| Scenario | HTTP | Outcome |
| :--- | :---: | :--- |
| `GET /health` | 200 | `status: ok`, `database_connected: true` (`sqlite_fallback`), `ml_model_ready: true`, `llm_configured: false` |
| `OPTIONS /analyze-startup` (CORS from `http://localhost:5173`) | 200 | `Access-Control-Allow-Origin: http://localhost:5173` |
| `GET /docs` & `/openapi.json` | 200 | Swagger UI loads; 13 OpenAPI paths registered |
| `POST /predict-success` (`VALID_SEED`) | 200 | `48.37%` exit alignment (`Moderate / Mixed Outcome Alignment`), 8 SHAP factors |
| `POST /predict-success` (`HIGH_FUNDING`) | 200 | `71.91%` (`Strong Historical Exit Alignment`), 8 SHAP factors |
| `POST /predict-success` (`LOW_FUNDING`) | 200 | `22.56%` (`Elevated Historical Closure Risk`), 8 SHAP factors |
| `POST /predict-success` (`EARLY_IDEA_NO_CAPITAL`) | 200 | `insufficient_evidence` guard triggered (`prob=None`, 0 SHAP factors) |
| `POST /predict-success` (`ESTABLISHED_GROWTH`) | 200 | `68.14%` (`Strong Historical Exit Alignment`), 8 SHAP factors |
| `POST /predict-success` (`BIOTECH_GBR`) | 200 | `40.13%` (`Elevated Historical Closure Risk`), 8 SHAP factors |
| `POST /predict-success` (`CLEANTECH_IND`) | 200 | `21.07%` (`Elevated Historical Closure Risk`), 8 SHAP factors |
| `POST /predict-success` (`INVALID_NEG_FUNDING`) | 422 | Rejected cleanly by Pydantic (`>= 0`) |
| `POST /predict-success` (`INVALID_RATING_HIGH`) | 422 | Rejected cleanly by Pydantic (`<= 5`) |
| `POST /predict-success` (`EXTREME_VALUES`) | 200 | `70.39%` (no NaN/overflow/crash) |
| `POST /validate-market` | 200 | Returned attractiveness, fit, and experiments |
| `POST /analyze-financials` | 200 | Returned P/L, runway, funding gap, 12-month projection |
| `POST /analyze-risks` | 200 | Returned 8 risk dimensions and aggregate score |
| `POST /analyze-competitors` (with & without competitors) | 200 | Analyzed user entries; zero fabricated names/pricing when empty |
| `POST /generate-recommendations` | 200 | Dynamically shifted top rec (funding gap vs. zero-customer discovery) |
| `POST /analyze-startup` | 200 | `id=1`, `persisted=True`, `readiness=95.0`, `risk_dims=8`, PDF generated |
| `GET /analysis/1/pdf` | 200 | `application/pdf`, `8,240` bytes, valid `%PDF` header |
| `GET /analysis-history` & `DELETE /analysis/1` | 200 | Count `1` → `0` confirmed |

## 4. Browser End-to-End Verification (`http://127.0.0.1:5173`)
Verified in live browser session against backend on `http://127.0.0.1:8001`:
- **Home (`/`):** Loaded cleanly; System Health showed `API Online`, `DB: sqlite_fallback (OK)`, `ML: XGBoost Ready`, `LLM: Unconfigured (Local Mode)`; benchmark chart rendered (`79.3%` ROC-AUC on `6,295` startups).
- **Analyze (`/analyze`):** All 6 sections (A–F, 49 fields) rendered; **Load Editable Example** populated `FinPulse Analytics`; submission succeeded.
- **Results (`/results`):** Rendered Readiness Rubric (`95/100`), ML estimate (`41.6%`), Market (`Strong`), Financials (`21.1 mo` runway, `-$18.0K` monthly P/L, `$270.0K` funding gap), Risk (`Low (32)`), all SVG charts, SWOT, and recommendations.
- **All sub-pages:** `/prediction`, `/market`, `/financials`, `/risks`, `/competitors`, `/swot`, `/recommendations`, `/reports`, `/about`, and `/history` all rendered with zero blank screens or crashes.
- **Cleanup:** Test entry deleted from `/history` and verified gone after refresh.
- **Console / Network Errors:** `0` console errors, `0` failed network requests.

## 5. Minor Issues & Observations
1. **Port 8000 conflict (environment, not code bug):** Another process (`PID 2620`) on this machine is listening on `127.0.0.1:8000`. Verification ran on `127.0.0.1:8001`.
2. **PostgreSQL not running locally:** App used the designed SQLite fallback (`database/local_startup_validation.db`).
3. **LLM unconfigured:** `LLM_PROVIDER=none`, so AI Idea Evaluation runs in local configuration-notice mode without fabricating text.
4. **Minor UI polish items noticed (left untouched to preserve existing repo code):**
   - `/results` heading shows nested closing parentheses: `AI Idea Evaluation (Configuration Notice (External LLM API Not Active))`.
   - When 0 SWOT weaknesses are triggered, the **Weaknesses** card displays empty without placeholder text.
