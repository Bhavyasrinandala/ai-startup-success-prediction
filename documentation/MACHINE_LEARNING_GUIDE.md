# Machine Learning Guide

## Dataset Source & Provenance
- **File:** `dataset/raw/investments_VC.csv` (12,534,978 bytes)
- **Source:** Public Crunchbase Startup Investments historical snapshot (`mwirtz946/startup_success_classifier` GitHub mirror — no authentication or API key required).
- **Temporal Window:** Founding dates bounded `[1950, 2015]`, snapshot date `2015-01-01`.

## Preprocessing & Data Leakage Prevention (`dataset/preprocess.py`)
1. **Deduplication:** Drops all-null rows (`4,856`), exact duplicates (`4,855` raw), and resolves duplicate `permalink` rows (`2`) by preferring higher funding rounds and completeness.
2. **Parsing & Bounds:** Cleans string USD amounts (treating `"-"` as `NaN`, never fabricating values). Coerces out-of-range dates (`<1950` or `>2015`) to `NaT` (`160` `founded_at`, `11` `first_funding_at`, `7` `last_funding_at`).
3. **Target Creation:**
   - `acquired` / `ipo` → `1` (`successful`: `3,692`)
   - `closed` → `0` (`failed_closed`: `2,603`)
   - `operating` (`41,827`) and unknown (`1,314`) are **excluded** from supervised training (never assumed successful).
4. **Leakage Exclusions:** `status`, `outcome_category`, `target_success`, `post_ipo_equity`, `post_ipo_debt`, `secondary_market`.
5. **Train/Test Split:** Stratified 80/20 split (`5,036` train / `1,259` test, `random_state=42`).
6. **Feature Pipeline (`ColumnTransformer`, fit strictly on `X_train`):**
   - Numeric (28 features): `SimpleImputer(strategy="median")` + `StandardScaler()`.
   - Categorical (`market`, `country_code`): `SimpleImputer(fill_value="Unknown")` + `OneHotEncoder(handle_unknown="ignore", min_frequency=20)`.
   - Total encoded features: **83**.

## Model Training & Actual Results (`machine_learning/train.py`)
5-fold `StratifiedKFold` cross-validation on `X_train` + holdout evaluation on `X_test` (`1,259` rows), reproduced locally on **2026-12-30**:

| Model | Holdout ROC-AUC | Holdout F1 | Holdout Accuracy | Holdout Brier | 5-Fold CV ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0.7677 | 0.7360 | 0.7014 | — | 0.7816 |
| Decision Tree | 0.7515 | 0.7281 | 0.6998 | — | 0.7606 |
| Random Forest | 0.7838 | 0.7478 | 0.7101 | — | 0.7924 |
| Gradient Boosting | 0.7869 | 0.7745 | 0.7220 | — | 0.7966 |
| **XGBoost (Selected)** | **0.7886** | **0.7739** | **0.7220** | **0.1835** | **0.7986** |
| **Calibrated XGBoost (Isotonic, Active)** | **0.7933** | **0.7787** | **0.7260** | **0.1806** | — |

Calibration uses `CalibratedClassifierCV(best_pipe, method="isotonic", cv=5)` and is automatically kept because it lowered the Brier score (`0.1835` → `0.1806`).

## Explainability (SHAP)
- **Global Importance:** Computed with `shap.TreeExplainer` (or `LinearExplainer` for Logistic Regression) on up to 400 holdout rows.
  - Top 5 local reproduction features: `num__funding_total_usd` (`0.4153`), `num__funding_span_days` (`0.2075`), `num__category_count` (`0.18975`), `cat__country_code_USA` (`0.18308`), `num__startup_age_years` (`0.18181`).
- **Local Per-Startup Explanation:** `StartupSuccessPredictor._explain_instance()` returns the top 8 features driving each individual prediction along with direction (`Positive` / `Negative`) and signed SHAP contribution.

## Inference & Insufficient Evidence Guard (`machine_learning/predictor.py`)
- `machine_learning/features.py` maps Sections A–F user inputs into the Crunchbase feature schema **without fabricating** missing values.
- If fewer than 4 of 5 key signals (`industry_or_market`, `country`, `founding_year`, `capital_or_funding`, `stage`) are present or `capital_or_funding` is missing, it returns `model_status: "insufficient_evidence"` and `success_probability: None`.
- If `models/startup_success_model.joblib` is missing, it returns `model_status: "not_trained"` and never fabricates a probability.

## Limitations
The historical Crunchbase snapshot lacks revenue, employee headcount, founder experience, market size (TAM/SAM/SOM), CAC/LTV, and competitor counts. Predictions represent **historical venture exit alignment (acquired vs. closed)**, not a guaranteed outcome.
