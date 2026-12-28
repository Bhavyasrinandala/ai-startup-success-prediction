# Dataset & Preprocessing Quality Report

## Source & Provenance
- **Dataset:** Crunchbase Startup Investments Historical Snapshot (`investments_VC.csv`), obtained from public educational mirror `mwirtz946/startup_success_classifier`.
- **Temporal Window:** Founding years bounded `[1950, 2015]`, funding events through `2015-01-01`.

## Dimensions & Deduplication
- **Raw CSV:** 54,294 rows x 39 columns
- **All-Null Rows Removed:** 4,856 (exact duplicate rows: 4,855)
- **Duplicate Permalinks Resolved:** 2
- **Cleaned Dataset:** 49,436 rows x 48 columns
- **ML Documented-Outcome Dataset:** 6,295 rows x 34 columns

## Target Variable & Class Distribution
- **Successful (`acquired` = 1):** 3,692 (58.65%)
- **Failed / Closed (`closed` = 0):** 2,603 (41.35%)
- **Excluded `operating` / unknown status:** 43,141 rows (not labeled successful).
- **Imbalance Ratio:** 1.418:1

## Data Limitations & Leakage Controls
- Public snapshot omits revenue, employee headcount, founder experience, market size (TAM/SAM/SOM), CAC/LTV, and competitor counts. Missing columns are never fabricated.
- Excluded leakage columns: status, outcome_category, target_success, post_ipo_equity, post_ipo_debt, secondary_market.
- Imputation, scaling, and frequency-thresholded one-hot encoding (`min_frequency=20`) are fit strictly on `X_train`.