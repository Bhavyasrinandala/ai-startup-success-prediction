"""Feature mapping from Startup Input Form (Sections A-F) to Crunchbase ML schema."""

from datetime import datetime, timezone
from typing import Any, Optional

import numpy as np
import pandas as pd

from dataset.preprocess import (
    FUNDING_TYPE_COLUMNS,
    ML_CATEGORICAL_FEATURES,
    ML_NUMERIC_FEATURES,
)

COUNTRY_TO_ISO3: dict[str, str] = {
    "united states": "USA",
    "usa": "USA",
    "us": "USA",
    "united kingdom": "GBR",
    "uk": "GBR",
    "gbr": "GBR",
    "canada": "CAN",
    "can": "CAN",
    "india": "IND",
    "ind": "IND",
    "germany": "DEU",
    "deu": "DEU",
    "france": "FRA",
    "fra": "FRA",
    "china": "CHN",
    "chn": "CHN",
    "israel": "ISR",
    "isr": "ISR",
    "spain": "ESP",
    "esp": "ESP",
    "australia": "AUS",
    "aus": "AUS",
    "singapore": "SGP",
    "sgp": "SGP",
    "brazil": "BRA",
    "bra": "BRA",
    "netherlands": "NLD",
    "nld": "NLD",
    "sweden": "SWE",
    "swe": "SWE",
    "japan": "JPN",
    "jpn": "JPN",
}

STAGE_TO_ESTIMATED_ROUNDS: dict[str, Optional[float]] = {
    "Idea": 0.0,
    "MVP": 0.0,
    "Pre-Seed": 1.0,
    "Seed": 1.0,
    "Series A": 2.0,
    "Series B+": 3.0,
    "Growth": 3.0,
}


def _normalize_country_code(country: Optional[str]) -> Any:
    if not country or not country.strip():
        return np.nan
    key = country.strip().lower()
    if key in COUNTRY_TO_ISO3:
        return COUNTRY_TO_ISO3[key]
    if len(country.strip()) == 3:
        return country.strip().upper()
    return country.strip().upper()[:3]


def map_startup_input_to_model_row(startup_input: dict[str, Any]) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Map user startup submission to ML feature columns without fabricating missing values.

    Returns (single-row DataFrame, evidence_metadata).
    """
    current_year = datetime.now(timezone.utc).year
    founding_year = startup_input.get("founding_year")
    age_years: Any = np.nan
    if founding_year is not None:
        age_years = max(float(current_year - int(founding_year)), 0.0)

    initial_inv = startup_input.get("initial_investment")
    available_cap = startup_input.get("available_capital")

    # Use user-reported committed capital (initial investment + available capital) if present
    committed_parts = [float(v) for v in (initial_inv, available_cap) if v is not None and v > 0]
    funding_total: Any = sum(committed_parts) if committed_parts else np.nan
    log_funding: Any = float(np.log1p(funding_total)) if pd.notna(funding_total) else np.nan

    stage = str(startup_input.get("current_startup_stage") or "").strip()
    rounds_est: Any = STAGE_TO_ESTIMATED_ROUNDS.get(stage, np.nan)
    if pd.notna(funding_total) and funding_total > 0 and (pd.isna(rounds_est) or rounds_est == 0):
        rounds_est = 1.0

    funding_per_round: Any = (
        float(funding_total / rounds_est)
        if (pd.notna(funding_total) and pd.notna(rounds_est) and rounds_est > 0)
        else np.nan
    )

    market = (startup_input.get("industry") or startup_input.get("business_category") or "").strip()
    country_code = _normalize_country_code(startup_input.get("country"))

    row: dict[str, Any] = {
        "funding_total_usd": funding_total,
        "log_funding_total_usd": log_funding,
        "funding_rounds": rounds_est,
        "funding_per_round_usd": funding_per_round,
        "founded_year": float(founding_year) if founding_year is not None else np.nan,
        "startup_age_years": age_years,
        "days_to_first_funding": np.nan,
        "funding_span_days": np.nan,
        "category_count": 1.0 if market else np.nan,
        "has_homepage": 1.0,
        "market": market if market else np.nan,
        "country_code": country_code,
    }
    for col in FUNDING_TYPE_COLUMNS:
        row[col] = np.nan

    # Assign committed capital to seed/venture bucket only when stage explicitly indicates it
    if pd.notna(funding_total) and funding_total > 0:
        if stage in {"Pre-Seed", "Seed"}:
            row["seed"] = funding_total
            row["venture"] = 0.0
        elif stage in {"Series A", "Series B+", "Growth"}:
            row["venture"] = funding_total
            row["seed"] = 0.0

    all_cols = ML_NUMERIC_FEATURES + ML_CATEGORICAL_FEATURES
    df = pd.DataFrame([{c: row.get(c, np.nan) for c in all_cols}], columns=all_cols)

    # Assess evidence coverage so the predictor never overclaims on sparse idea-only inputs
    key_signals = {
        "industry_or_market": bool(market),
        "country": pd.notna(country_code),
        "founding_year": founding_year is not None,
        "capital_or_funding": pd.notna(funding_total),
        "stage": bool(stage),
    }
    present_count = sum(1 for v in key_signals.values() if v)
    evidence_meta = {
        "signals_present": present_count,
        "signals_total": len(key_signals),
        "signal_flags": key_signals,
        "evidence_sufficient": present_count >= 4 and pd.notna(funding_total),
    }
    return df, evidence_meta
