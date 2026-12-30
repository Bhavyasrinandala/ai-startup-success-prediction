"""Section 12: SWOT Analysis Module grounded in startup inputs and quantitative metrics."""

from typing import Any


def generate_swot_analysis(
    startup_input: dict[str, Any],
    market: dict[str, Any],
    financial: dict[str, Any],
    risk: dict[str, Any],
) -> dict[str, Any]:
    """Build Strengths, Weaknesses, Opportunities, Threats, and cross-quadrant strategies."""
    strengths: list[str] = []
    weaknesses: list[str] = []
    opportunities: list[str] = []
    threats: list[str] = []

    # Strengths (internal positives)
    strengths.append(f"Clear differentiation claim: {startup_input['unique_selling_proposition'].rstrip('.')}.")
    if float(startup_input["founder_experience_years"]) >= 3:
        strengths.append(f"Experienced leadership ({startup_input['founder_experience_years']} years founder domain experience).")
    if float(startup_input["technical_expertise_rating"]) >= 4:
        strengths.append(f"Strong technical capability ({startup_input['technical_expertise_rating']}/5 rating).")
    if int(startup_input["existing_customers"]) > 0:
        strengths.append(f"Early market validation with {startup_input['existing_customers']} existing customer(s).")
    if financial.get("estimated_monthly_profit_or_loss") is not None and financial["estimated_monthly_profit_or_loss"] >= 0:
        strengths.append("Positive projected monthly operating margin from provided unit assumptions.")

    # Weaknesses (internal limitations)
    if financial.get("missing_inputs"):
        weaknesses.append(f"Incomplete financial visibility (missing: {', '.join(financial['missing_inputs'])}).")
    if financial.get("estimated_monthly_profit_or_loss") is not None and financial["estimated_monthly_profit_or_loss"] < 0:
        burn_abs = abs(financial["estimated_monthly_profit_or_loss"])
        weaknesses.append(
            f"Negative projected monthly cash flow (-${burn_abs:,.0f}/month net burn)."
        )
    if financial.get("funding_gap") is not None and financial["funding_gap"] > 0:
        weaknesses.append(
            f"Unclosed funding gap of ${financial['funding_gap']:,.0f} between capital available and stated requirements."
        )
    if financial.get("runway_months") is not None and financial["runway_months"] < 9:
        weaknesses.append(f"Constrained cash runway ({financial['runway_months']} months at projected net burn).")
    if int(startup_input["existing_customers"]) == 0:
        weaknesses.append("Zero paying/active customers recorded so far; demand remains unverified.")
    if int(startup_input["number_of_founders"]) == 1:
        weaknesses.append("Single-founder execution concentration.")
    if startup_input["product_development_status"] in {"Concept", "Wireframe / Prototype"}:
        weaknesses.append(f"Early build maturity ({startup_input['product_development_status']}).")
    if float(startup_input["business_experience_rating"]) < 3.5:
        weaknesses.append(
            f"Developing commercial/business leadership rating ({startup_input['business_experience_rating']}/5)."
        )

    # Opportunities (external positives)
    if startup_input["market_demand"] in {"High", "Medium"}:
        opportunities.append(f"{startup_input['market_demand']} stated market demand in {startup_input['industry']}.")
    if startup_input["customer_problem_severity"] in {"Critical", "High"}:
        opportunities.append(f"{startup_input['customer_problem_severity']} customer problem severity supports faster urgency.")
    if market.get("market_growth_estimate_pct") is not None and market["market_growth_estimate_pct"] >= 10:
        opportunities.append(f"Expanding sector growth estimate ({market['market_growth_estimate_pct']:.1f}% annually).")
    opportunities.append(f"Focused beachhead entry for {startup_input['target_audience']} ({startup_input['customer_segment']}).")

    # Threats (external challenges)
    if "High" in market["competition_intensity"]:
        threats.append("High competitive intensity could elevate customer acquisition cost.")
    else:
        threats.append("Incumbent alternatives and status-quo buyer inertia may slow sales velocity.")
    threats.append("Macro funding sensitivity if break-even or traction milestones slip.")
    for dim in risk["risk_dimensions"]:
        if dim["severity"] in {"Critical", "High"}:
            threats.append(f"{dim['category']} rated {dim['severity']}: {dim['description']}")

    actionable_strategies = [
        {
            "quadrant": "SO (Leverage Strengths for Opportunities)",
            "strategy": f"Use your USP ({startup_input['unique_selling_proposition']}) to win 3-5 design partners in {startup_input['target_audience']}.",
        },
        {
            "quadrant": "WO (Address Weaknesses via Opportunities)",
            "strategy": "Close missing financial/validation gaps via lean pilot billing before committing fixed overhead.",
        },
        {
            "quadrant": "ST (Use Strengths to Mitigate Threats)",
            "strategy": f"Anchor positioning on {startup_input['competitive_advantage']} to protect pricing power against incumbents.",
        },
        {
            "quadrant": "WT (Defensive Risk Reduction)",
            "strategy": "Control monthly burn and implement weekly customer retention & CAC tracking to prevent runway compression.",
        },
    ]

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "opportunities": opportunities,
        "threats": threats[:6],
        "actionable_strategies": actionable_strategies,
    }
