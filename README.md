# StartupIQ — AI Startup Success Prediction & Validation Platform

An independently maintained, upgraded version of the **AI Startup Success Prediction and Validation System**, providing founders, students, and analysts with calibrated ML startup outcome modeling (Scikit-learn, XGBoost, SHAP), financial feasibility math, market & competitor diagnostics, 8-dimension risk scoring, SWOT analysis, phased action recommendations, PostgreSQL/SQLite persistence, and ReportLab PDF export.

> **Attribution & License Note:** Built on top of the original academic project by **Bhavyasrinandala** ([Bhavyasrinandala/ai-startup-success-prediction](https://github.com/Bhavyasrinandala/ai-startup-success-prediction)). No `LICENSE` file was present in the upstream repository; attribution and original git history are preserved on the local `startupiq` branch.

## Key Capabilities
- **Calibrated ML + SHAP Explainability:** Trains and 5-fold cross-validates Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, and XGBoost on `6,295` historical Crunchbase startups (acquired/IPO vs. closed; active operating startups excluded from binary labels). Isotonic-calibrated XGBoost achieved **ROC-AUC `0.7933`**, **F1 `0.7787`**, **Brier `0.1806`**.
- **Honest Insufficient-Evidence Guard:** Missing capital/funding or sparse inputs return `insufficient_evidence` instead of fabricating probabilities.
- **Financial Feasibility Math:** Monthly P/L, margin, burn rate, runway, funding gap, break-even, and 12-month projection chart with formatted USD tooltips.
- **Market Validation & Competitor Analysis:** Transparent reliability labels; never invents competitor names or pricing.
- **8-Dimension Risk Scoring:** Financial, Market, Competition, Operational, Technology, Management, Customer Acquisition, and Scalability.
- **SWOT & Phased Recommendations:** Now includes negative cash-flow, funding-gap, and business-experience checks in SWOT Weaknesses plus clean empty-state handling.
- **Searchable Evaluation History & PDF Reports:** Filter saved analyses by startup, industry, or stage, view full results, and download ReportLab PDF reports.
- **Dual Database Backend:** PostgreSQL primary with automatic SQLite fallback (`database/local_startup_validation.db`).

## Quick Start (Windows PowerShell)

### Option A — Single Terminal One-Liner (Uses port `8001` if port `8000` is busy)
```powershell
cd C:\Users\gellu\OneDrive\Desktop\ai-startup-success-prediction; Start-Process powershell -ArgumentList "-NoExit","-Command","cd C:\Users\gellu\OneDrive\Desktop\ai-startup-success-prediction; .\.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8001 --reload"; $env:VITE_API_BASE_URL='http://127.0.0.1:8001'; npm.cmd --prefix frontend run dev
```
Open **`http://localhost:5173`** (Swagger API docs: **`http://127.0.0.1:8001/docs`**).

### Option B — Two Terminals (Default port `8000`)
```powershell
# Terminal 1 — Backend
.\.venv\Scripts\Activate.ps1
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Frontend
npm.cmd --prefix frontend run dev
```

## Automated Tests & Production Build
```powershell
.\.venv\Scripts\pytest.exe -v
npm.cmd --prefix frontend run build
```

## Documentation
- [INSTALLATION_GUIDE.md](documentation/INSTALLATION_GUIDE.md)
- [COMPLETE_PROJECT_GUIDE.md](documentation/COMPLETE_PROJECT_GUIDE.md)
- [PROJECT_ARCHITECTURE.md](documentation/PROJECT_ARCHITECTURE.md)
- [API_DOCUMENTATION.md](documentation/API_DOCUMENTATION.md)
- [DATABASE_GUIDE.md](documentation/DATABASE_GUIDE.md)
- [MACHINE_LEARNING_GUIDE.md](documentation/MACHINE_LEARNING_GUIDE.md)
- [FRONTEND_GUIDE.md](documentation/FRONTEND_GUIDE.md)
- [CUSTOMIZATION_GUIDE.md](documentation/CUSTOMIZATION_GUIDE.md)
- [TESTING_REPORT.md](documentation/TESTING_REPORT.md)
- [CHANGELOG.md](documentation/CHANGELOG.md)
