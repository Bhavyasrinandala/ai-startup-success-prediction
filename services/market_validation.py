"""Section 8: Market Validation Module."""

import json
from typing import Any

from utils.config import PROJECT_ROOT
from utils.helpers import format_currency

PREPROCESS_SUMMARY_PATH = PROJECT_ROOT / "dataset" / "processed" / "preprocessing_summary.json"


def _load_historical_industries() -> set[str]:
    if not PREPROCESS_SUMMARY_PATH.exists():
        return set()
    try:
        data = json.loads(PREPROCESS_SUMMARY_PATH.read_text(encoding="utf-8"))
        return {str(x).lower() for x in data.get("known_industries", [])}
    except Exception:  # noqa: BLE001
        return set()


def validate_market(startup_input: dict[str, Any]) -> dict[str, Any]:
    """Evaluate market attractiveness, fit, competition intensity, and validation steps."""
    market_size = startup_input.get("estimated_market_size")
    demand = startup_input["market_demand"]
    growth = startup_input.get("market_growth_estimate_pct")
    severity = startup_input["customer_problem_severity"]
    competitor_text = (startup_input.get("existing_competitors") or "").strip()
    competitor_items = startup_input.get("competitors") or []

    # Transparent attractiveness rating based on user-supplied demand, severity, and growth
    points = 0
    if demand == "High":
        points += 2
    elif demand == "Medium":
        points += 1

    if severity in {"Critical", "High"}:
        points += 2
    elif severity == "Medium":
        points += 1

    if growth is not None:
        if growth >= 15.0:
            points += 2
        elif growth >= 5.0:
            points += 1
    if market_size is not None and market_size >= 100_000_000:
        points += 1

    if points >= 5:
        attractiveness = "Strong"
    elif points >= 3:
        attractiveness = "Moderate"
    else:
        attractiveness = "Early / Unproven"

    comp_count = len(competitor_items)
    if comp_count >= 5 or len(competitor_text) > 120:
        competition_intensity = "High (Multiple Named Competitors)"
    elif comp_count >= 1 or len(competitor_text) > 10:
        competition_intensity = "Moderate (Active Incumbents Noted)"
    else:
        competition_intensity = "Unverified / Early Assessment"

    known_ind = _load_historical_industries()
    industry_lower = startup_input["industry"].strip().lower()
    if industry_lower in known_ind:
        trend_note = (
            f"'{startup_input['industry']}' appears among top historical venture sectors in the Crunchbase 2015 snapshot "
            "(Source: Historical Crunchbase Investments Dataset)."
        )
    else:
        trend_note = (
            "Live external market trend feeds are not configured; market assessment is preliminary and based strictly on user inputs."
        )

    fit_assessment = (
        f"Addresses '{startup_input['customer_problem_severity']}' severity problem for "
        f"{startup_input['target_audience']} ({startup_input['customer_segment']}) via {startup_input['business_model']}."
    )

    opportunities = [
        f"Target market '{startup_input['target_market']}' with '{demand}' stated demand.",
        f"Differentiation leverage: {startup_input['competitive_advantage'].rstrip('.')}.",
    ]
    if market_size is not None:
        opportunities.append(f"User-estimated addressable market size: {format_currency(market_size)}.")
    if growth is not None:
        opportunities.append(f"User-estimated annual market growth: {growth:.1f}%.")

    challenges = [
        "Market demand and willingness-to-pay remain assumptions until validated with paying pilots.",
        f"Entry barrier / competitive context: {competition_intensity}.",
    ]
    if market_size is None or growth is None:
        challenges.append("Estimated market size and/or growth rate not supplied; bottom-up TAM/SAM sizing is recommended.")

    validation_experiments = [
        {
            "method": "Customer Discovery Interviews",
            "goal": f"Validate '{severity}' problem severity with 15-20 target buyers in {startup_input['customer_segment']}.",
        },
        {
            "method": "Structured Demand Survey",
            "goal": "Quantify current workaround spend and willingness-to-pay against proposed pricing.",
        },
        {
            "method": "Landing Page & Smoke Test",
            "goal": "Measure signup/waitlist conversion rate for the core USP before scaling engineering.",
        },
        {
            "method": "MVP & Pilot Testing",
            "goal": "Run a time-boxed 4-6 week pilot with 3-5 design partners to verify activation and retention.",
        },
        {
            "method": "Competitor Research",
            "goal": "Audit competitor pricing, onboarding friction, and G2/customer reviews to verify differentiation.",
        },
    ]

    return {
        "data_reliability_label": "Preliminary Market Assessment (Based on User Inputs & Assumptions)",
        "market_attractiveness": attractiveness,
        "target_customer_suitability": f"{startup_input['target_audience']} ({startup_input['customer_segment']})",
        "demand_assumptions": f"Stated demand: {demand}; Problem severity: {severity}.",
        "problem_solution_fit": fit_assessment,
        "competition_intensity": competition_intensity,
        "industry_trend_note": trend_note,
        "estimated_market_size": market_size,
        "market_growth_estimate_pct": growth,
        "opportunities": opportunities,
        "challenges": challenges,
        "validation_experiments": validation_experiments,
    }
