# Final-Year Project Presentation Deck
## AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM

---

### Slide 1: Title & Team
- **Project Title:** AI STARTUP SUCCESS PREDICTION AND VALIDATION SYSTEM
- **Subtitle:** AI-Powered Business Intelligence, Startup Evaluation and Predictive Analytics Platform
- **Guide:** Dr. Ch. Asha Jyothi
- **Team Members:** N. Bhavya Sri (`23XW1A6619`), K. Sai Prabhas (`23XW1A6613`), G. Manohar (`23XW1A6610`), P. Bhavani (`24XW5A6616`)

---

### Slide 2: Problem Statement & Motivation
- Early-stage startups frequently fail due to unvalidated market demand, premature burn/runway exhaustion, weak differentiation, and fragmented financial planning.
- Founders and analysts lack a unified, explainable, data-driven diligence platform that separates statistical ML benchmarks from deterministic business math.

---

### Slide 3: System Architecture & Tech Stack
- **Frontend:** React 19, Vite, TypeScript, Tailwind CSS, Recharts, Lucide React, React Router (navy/white/light-blue SaaS theme + dark mode).
- **Backend:** Python 3.13, FastAPI, Pydantic v2, SQLAlchemy ORM.
- **Database:** PostgreSQL primary with optional SQLite local development fallback (`7` normalized tables).
- **Machine Learning:** Scikit-learn, XGBoost, Joblib, SHAP (`TreeExplainer` / `LinearExplainer`), `CalibratedClassifierCV`.
- **Reporting & AI:** ReportLab PDF generation, configurable external LLM integration (`openai_compatible` / `gemini` via `.env`).

---

### Slide 4: Dataset Sourcing & Data Engineering
- **Dataset:** Public Crunchbase Startup Investments historical snapshot (`investments_VC.csv`), `54,294` raw rows -> `49,436` unique deduplicated companies.
- **Target Integrity:** `acquired` (`3,692`) = `1`, `closed` (`2,603`) = `0`; `41,827` `operating` startups excluded from binary labels rather than assumed successful.
- **Leakage Controls:** Removed `post_ipo_equity`, `post_ipo_debt`, `secondary_market`, and bounded dates (`[1950, 2015]`).
- **8 EDA Charts:** Industry, Country, Funding (`log10`), Survival/Closure, Funding vs. Outcome, Industry Outcomes, Age Analysis, Correlation Heatmap.

---

### Slide 5: Machine Learning Comparison & SHAP Explainability
Trained on `6,295` documented-outcome startups (`5,036` train / `1,259` holdout test, 5-fold Stratified CV):
- **Logistic Regression:** ROC-AUC `76.77%` | F1 `73.60%` | Accuracy `70.14%`
- **Decision Tree:** ROC-AUC `75.15%` | F1 `72.81%` | Accuracy `69.98%`
- **Random Forest:** ROC-AUC `78.38%` | F1 `74.78%` | Accuracy `71.01%`
- **Gradient Boosting:** ROC-AUC `78.68%` | F1 `77.45%` | Accuracy `72.20%`
- **XGBoost (Selected + Isotonic Calibration):** Holdout ROC-AUC `79.38%` | F1 `77.55%` | Accuracy `72.36%` | Brier `0.1802` | CV ROC-AUC `79.86%`
- **Top Global SHAP Drivers:** `funding_total_usd`, `funding_span_days`, `startup_age_years`, `country_code_USA`, `category_count`.

---

### Slide 6: Business Validation Modules
1. **Sections A–F Startup Intake** (supports optional fields without fabricating missing data)
2. **ML Statistical Prediction + Insufficient-Evidence Guard**
3. **Configurable LLM Idea Analysis** (graceful configuration notice when no API key is set)
4. **Market Validation** + 5 structured validation experiments
5. **Financial Feasibility Engine** (monthly P/L, runway, funding gap, 12-month projections)
6. **8-Dimension Transparent Risk Assessment** (0–100 rubric with explicit scoring basis)
7. **Competitor & SWOT Analysis** (4-quadrant cards + SO/WO/ST/WT strategies)
8. **Prioritized Recommendations & ReportLab PDF Export**

---

### Slide 7: Limitations & Future Scope
- Historical Crunchbase dataset ends around `2015-01-01` and omits revenue/headcount/CAC/LTV; therefore ML outputs represent historical exit-alignment estimates rather than guarantees.
- Future enhancements: live SEC Form D / Crunchbase enterprise feeds, multi-user authentication, and interactive scenario sensitivity sliders.
