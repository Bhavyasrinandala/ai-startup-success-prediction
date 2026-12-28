"""Data cleaning, leakage prevention, feature engineering, and preprocessor pipeline."""

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from utils.config import PROJECT_ROOT
from utils.logger import get_logger

logger = get_logger(__name__)

RAW_CSV_PATH = PROJECT_ROOT / "dataset" / "raw" / "investments_VC.csv"
PROCESSED_DIR = PROJECT_ROOT / "dataset" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"

SNAPSHOT_DATE = pd.Timestamp("2015-01-01")
MIN_VALID_YEAR = 1950
MAX_VALID_YEAR = 2015

LEAKAGE_COLUMNS: list[str] = [
    "status",
    "outcome_category",
    "target_success",
    "post_ipo_equity",
    "post_ipo_debt",
    "secondary_market",
]

FUNDING_TYPE_COLUMNS: list[str] = [
    "seed",
    "venture",
    "equity_crowdfunding",
    "undisclosed",
    "convertible_note",
    "debt_financing",
    "angel",
    "grant",
    "private_equity",
    "product_crowdfunding",
    "round_A",
    "round_B",
    "round_C",
    "round_D",
    "round_E",
    "round_F",
    "round_G",
    "round_H",
]

ML_NUMERIC_FEATURES: list[str] = [
    "funding_total_usd",
    "log_funding_total_usd",
    "funding_rounds",
    "funding_per_round_usd",
    "founded_year",
    "startup_age_years",
    "days_to_first_funding",
    "funding_span_days",
    "category_count",
    "has_homepage",
] + FUNDING_TYPE_COLUMNS

ML_CATEGORICAL_FEATURES: list[str] = [
    "market",
    "country_code",
]


def parse_funding_column(series: pd.Series) -> pd.Series:
    """Clean string-formatted USD values without fabricating missing '-' entries."""
    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
        .replace({"-": np.nan, "": np.nan, "nan": np.nan, "None": np.nan})
    )
    return pd.to_numeric(cleaned, errors="coerce")


def parse_bounded_dates(series: pd.Series) -> tuple[pd.Series, int]:
    """Parse dates and coerce Crunchbase out-of-range typos (<1950 or >2015) to NaT."""
    parsed = pd.to_datetime(series, errors="coerce")
    invalid_mask = parsed.notna() & (
        (parsed.dt.year < MIN_VALID_YEAR) | (parsed.dt.year > MAX_VALID_YEAR)
    )
    invalid_count = int(invalid_mask.sum())
    return parsed.mask(invalid_mask), invalid_count


def map_outcome_category(status_val: Any) -> str:
    """Partition documented exits, closures, active-unknown, and missing statuses."""
    if pd.isna(status_val):
        return "unknown_status"
    val = str(status_val).strip().lower()
    if val in {"acquired", "ipo"}:
        return "successful"
    if val == "closed":
        return "failed_closed"
    if val == "operating":
        return "active_unknown"
    return "unknown_status"


def compute_iqr_outliers(series: pd.Series) -> dict[str, Any]:
    """Compute quantile and IQR outlier diagnostics for a numeric series."""
    valid = series.dropna()
    if valid.empty:
        return {"count": 0, "median": None, "p99": None, "max": None, "outlier_count": 0, "outlier_pct": 0.0}
    q1 = float(valid.quantile(0.25))
    q3 = float(valid.quantile(0.75))
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    outliers = int((valid > upper).sum())
    return {
        "count": int(len(valid)),
        "q1": round(q1, 2),
        "median": round(float(valid.median()), 2),
        "q3": round(q3, 2),
        "iqr_upper": round(upper, 2),
        "p99": round(float(valid.quantile(0.99)), 2),
        "max": round(float(valid.max()), 2),
        "outlier_count": outliers,
        "outlier_pct": round(outliers / len(valid) * 100.0, 2),
    }


def build_preprocessor(
    numeric_features: list[str] | None = None,
    categorical_features: list[str] | None = None,
) -> ColumnTransformer:
    """Construct Scikit-learn ColumnTransformer with imputation, scaling, and encoding."""
    num_cols = numeric_features or ML_NUMERIC_FEATURES
    cat_cols = categorical_features or ML_CATEGORICAL_FEATURES

    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, num_cols),
            ("cat", categorical_pipe, cat_cols),
        ],
        remainder="drop",
    )


def run_preprocessing(
    raw_csv_path: Path | None = None,
    processed_dir: Path | None = None,
    models_dir: Path | None = None,
) -> dict[str, Any]:
    """Execute reproducible cleaning, target creation, train-only preprocessor fit, and exports."""
    src_path = raw_csv_path or RAW_CSV_PATH
    out_dir = processed_dir or PROCESSED_DIR
    mdl_dir = models_dir or MODELS_DIR

    if not src_path.exists():
        raise FileNotFoundError(
            f"Raw dataset missing at {src_path}. Run `python -m dataset.acquire` first."
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    mdl_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Reading raw dataset from %s ...", src_path)
    raw_df = pd.read_csv(src_path, encoding="latin-1", low_memory=False)
    raw_rows, raw_cols = raw_df.shape

    df = raw_df.copy()
    df.columns = df.columns.str.strip()

    all_null_rows = int(df.isna().all(axis=1).sum())
    exact_dup_rows = int(df.duplicated().sum())
    df = df.dropna(how="all").drop_duplicates().copy()

    for col in ["permalink", "name", "market", "status", "country_code", "state_code", "region", "city"]:
        if col in df.columns:
            df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())

    df["funding_total_usd"] = parse_funding_column(df["funding_total_usd"])
    df["funding_rounds"] = pd.to_numeric(df["funding_rounds"], errors="coerce")
    for col in FUNDING_TYPE_COLUMNS + ["post_ipo_equity", "post_ipo_debt", "secondary_market"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    dup_permalinks = int(df["permalink"].duplicated().sum())
    if dup_permalinks > 0:
        df["_completeness"] = df.notna().sum(axis=1)
        df = (
            df.sort_values(["funding_rounds", "_completeness"], ascending=[False, False])
            .drop_duplicates(subset=["permalink"], keep="first")
            .drop(columns=["_completeness"])
            .copy()
        )

    founded_dt, inv_founded = parse_bounded_dates(df["founded_at"])
    first_dt, inv_first = parse_bounded_dates(df["first_funding_at"])
    last_dt, inv_last = parse_bounded_dates(df["last_funding_at"])
    df["founded_at"] = founded_dt
    df["first_funding_at"] = first_dt
    df["last_funding_at"] = last_dt

    df["founded_year"] = pd.to_numeric(df["founded_year"], errors="coerce")
    df.loc[(df["founded_year"] < MIN_VALID_YEAR) | (df["founded_year"] > MAX_VALID_YEAR), "founded_year"] = np.nan
    df["founded_year"] = df["founded_year"].fillna(df["founded_at"].dt.year)

    df["startup_age_years"] = ((SNAPSHOT_DATE - df["founded_at"]).dt.days / 365.25).round(2)
    df.loc[df["startup_age_years"] < 0, "startup_age_years"] = np.nan

    d_first = (df["first_funding_at"] - df["founded_at"]).dt.days
    df["days_to_first_funding"] = d_first.where(d_first >= 0)

    f_span = (df["last_funding_at"] - df["first_funding_at"]).dt.days
    df["funding_span_days"] = f_span.where(f_span >= 0)

    df["category_count"] = (
        df["category_list"]
        .fillna("")
        .apply(lambda s: len([seg for seg in str(s).split("|") if seg.strip()]))
    )
    df["has_homepage"] = df["homepage_url"].notna().astype(int)
    df["funding_per_round_usd"] = np.where(
        (df["funding_total_usd"].notna()) & (df["funding_rounds"].fillna(0) > 0),
        df["funding_total_usd"] / df["funding_rounds"],
        np.nan,
    )
    df["log_funding_total_usd"] = np.log1p(df["funding_total_usd"])

    df["outcome_category"] = df["status"].apply(map_outcome_category)
    df["target_success"] = np.where(
        df["outcome_category"] == "successful",
        1.0,
        np.where(df["outcome_category"] == "failed_closed", 0.0, np.nan),
    )

    cleaned_path = out_dir / "startups_cleaned.csv"
    df.to_csv(cleaned_path, index=False)

    ml_df = df[df["target_success"].notna()].copy()
    ml_df["target_success"] = ml_df["target_success"].astype(int)

    selected_features = [c for c in (ML_NUMERIC_FEATURES + ML_CATEGORICAL_FEATURES) if c in ml_df.columns]
    ml_export_cols = ["permalink", "name"] + selected_features + ["outcome_category", "target_success"]
    ml_labeled_path = out_dir / "startups_ml_labeled.csv"
    ml_df[ml_export_cols].to_csv(ml_labeled_path, index=False)

    X = ml_df[selected_features]
    y = ml_df["target_success"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = build_preprocessor(
        numeric_features=[c for c in ML_NUMERIC_FEATURES if c in selected_features],
        categorical_features=[c for c in ML_CATEGORICAL_FEATURES if c in selected_features],
    )
    X_train_t = preprocessor.fit_transform(X_train)
    _ = preprocessor.transform(X_test)
    preprocessor_path = mdl_dir / "data_preprocessor.joblib"
    joblib.dump(preprocessor, preprocessor_path)

    outcome_counts = {str(k): int(v) for k, v in df["outcome_category"].value_counts().items()}
    ml_counts = {str(int(k)): int(v) for k, v in y.value_counts().items()}
    minority = min(ml_counts.values())
    majority = max(ml_counts.values())

    # Persist reference lists for frontend dropdowns (top industries & countries from real dataset)
    top_industries = df["market"].dropna().value_counts().head(60).index.tolist()
    top_countries = df["country_code"].dropna().value_counts().head(60).index.tolist()

    summary: dict[str, Any] = {
        "source_file": str(src_path.relative_to(PROJECT_ROOT)),
        "cleaned_file": str(cleaned_path.relative_to(PROJECT_ROOT)),
        "ml_labeled_file": str(ml_labeled_path.relative_to(PROJECT_ROOT)),
        "preprocessor_file": str(preprocessor_path.relative_to(PROJECT_ROOT)),
        "raw_shape": {"rows": int(raw_rows), "columns": int(raw_cols)},
        "cleaned_shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "ml_labeled_shape": {"rows": int(ml_df.shape[0]), "columns": int(len(ml_export_cols))},
        "duplicates": {
            "all_null_rows_removed": all_null_rows,
            "exact_duplicate_rows_raw": exact_dup_rows,
            "duplicate_permalinks_deduplicated": dup_permalinks,
        },
        "invalid_dates_nulled": {
            "founded_at": inv_founded,
            "first_funding_at": inv_first,
            "last_funding_at": inv_last,
        },
        "outcome_distribution_all": outcome_counts,
        "ml_target_distribution": {
            "successful_acquired_1": ml_counts.get("1", 0),
            "failed_closed_0": ml_counts.get("0", 0),
            "positive_rate_pct": round(ml_counts.get("1", 0) / len(ml_df) * 100.0, 2),
            "imbalance_ratio_majority_to_minority": round(majority / minority, 3) if minority > 0 else None,
        },
        "missing_pct_by_column": (df.isna().mean() * 100.0).round(2).sort_values(ascending=False).to_dict(),
        "outliers": {
            "funding_total_usd": compute_iqr_outliers(df["funding_total_usd"]),
            "funding_rounds": compute_iqr_outliers(df["funding_rounds"]),
            "startup_age_years": compute_iqr_outliers(df["startup_age_years"]),
            "days_to_first_funding": compute_iqr_outliers(df["days_to_first_funding"]),
        },
        "selected_features": selected_features,
        "excluded_leakage_columns": LEAKAGE_COLUMNS,
        "train_test_split": {
            "X_train_rows": int(X_train.shape[0]),
            "X_test_rows": int(X_test.shape[0]),
            "encoded_feature_count": int(X_train_t.shape[1]),
        },
        "known_industries": top_industries,
        "known_countries": top_countries,
    }
    (out_dir / "preprocessing_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info(
        "Preprocessing finished: %d cleaned rows, %d ML-labeled rows, %d encoded features.",
        df.shape[0],
        ml_df.shape[0],
        X_train_t.shape[1],
    )
    return summary


if __name__ == "__main__":
    summary = run_preprocessing()
    print(json.dumps({k: summary[k] for k in ["raw_shape", "cleaned_shape", "ml_labeled_shape", "ml_target_distribution", "train_test_split"]}, indent=2))
