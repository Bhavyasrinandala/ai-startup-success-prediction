"""Section 9: Financial Feasibility Analysis Engine."""

from typing import Any, Optional

from utils.helpers import format_currency, safe_divide


def analyze_financial_feasibility(startup_input: dict[str, Any]) -> dict[str, Any]:
    """Calculate financial feasibility metrics transparently from user-provided numbers."""
    initial_inv = startup_input.get("initial_investment")
    available_cap = startup_input.get("available_capital")
    monthly_rev = startup_input.get("expected_monthly_revenue")
    monthly_exp = startup_input.get("expected_monthly_expenses")
    funding_req = startup_input.get("funding_requirements")
    est_cac = startup_input.get("estimated_cac")
    user_margin_pct = startup_input.get("expected_profit_margin_pct")
    user_breakeven = startup_input.get("expected_break_even_months")

    missing_inputs: list[str] = []
    if initial_inv is None:
        missing_inputs.append("Initial investment")
    if available_cap is None:
        missing_inputs.append("Available capital")
    if monthly_rev is None:
        missing_inputs.append("Expected monthly revenue")
    if monthly_exp is None:
        missing_inputs.append("Expected monthly operating expenses")
    if funding_req is None:
        missing_inputs.append("Funding requirements")

    monthly_profit_loss: Optional[float] = None
    if monthly_rev is not None and monthly_exp is not None:
        monthly_profit_loss = round(float(monthly_rev) - float(monthly_exp), 2)

    calculated_margin_pct: Optional[float] = None
    if monthly_profit_loss is not None and monthly_rev is not None and monthly_rev > 0:
        calculated_margin_pct = round((monthly_profit_loss / float(monthly_rev)) * 100.0, 2)
    elif user_margin_pct is not None:
        calculated_margin_pct = round(float(user_margin_pct), 2)

    funding_gap: Optional[float] = None
    if funding_req is not None and available_cap is not None:
        funding_gap = round(max(float(funding_req) - float(available_cap), 0.0), 2)

    runway_months: Optional[float] = None
    if available_cap is not None and monthly_exp is not None:
        net_burn = max(float(monthly_exp) - float(monthly_rev or 0.0), 0.0)
        if net_burn > 0:
            runway_months = round(float(available_cap) / net_burn, 1)

    calculated_breakeven_months: Optional[float] = None
    if initial_inv is not None and monthly_profit_loss is not None and monthly_profit_loss > 0:
        calculated_breakeven_months = round(float(initial_inv) / monthly_profit_loss, 1)

    effective_breakeven = (
        calculated_breakeven_months
        if calculated_breakeven_months is not None
        else user_breakeven
    )

    # Feasibility status grounded strictly on available calculations
    if monthly_rev is None or monthly_exp is None:
        feasibility_status = "Incomplete Financial Inputs"
    elif monthly_profit_loss is not None and monthly_profit_loss >= 0 and (funding_gap or 0.0) == 0:
        feasibility_status = "Operationally Viable (Positive Monthly Margin)"
    elif runway_months is not None and runway_months >= 12.0 and (funding_gap or 0.0) <= float(available_cap or 0.0):
        feasibility_status = "Moderately Feasible (12+ Months Runway)"
    elif runway_months is not None and runway_months < 6.0:
        feasibility_status = "High Capital Pressure (<6 Months Runway)"
    else:
        feasibility_status = "Requires Funding / Unit-Economic Validation"

    # Build 12-month projection chart series ONLY if monthly revenue & expenses are supplied
    monthly_projection: list[dict[str, Any]] = []
    if monthly_rev is not None and monthly_exp is not None:
        cumulative = -float(initial_inv or 0.0)
        for m in range(1, 13):
            net = float(monthly_rev) - float(monthly_exp)
            cumulative += net
            monthly_projection.append(
                {
                    "month": f"M{m}",
                    "revenue": round(float(monthly_rev), 2),
                    "expenses": round(float(monthly_exp), 2),
                    "net_profit_loss": round(net, 2),
                    "cumulative_cash_position": round(cumulative, 2),
                }
            )

    assumptions = [
        "All financial metrics are estimates computed directly from user-supplied assumptions, not audited accounting results.",
        "12-month projection assumes constant user-entered monthly revenue and operating expenses before growth scaling.",
    ]
    if initial_inv is not None and monthly_profit_loss is not None and monthly_profit_loss <= 0:
        assumptions.append("Break-even period cannot be calculated mathematically while monthly expenses exceed monthly revenue.")

    indicators = [
        f"Total Initial Investment: {format_currency(initial_inv)}",
        f"Available Capital: {format_currency(available_cap)}",
        f"Estimated Monthly Net Profit/Loss: {format_currency(monthly_profit_loss)}",
        f"Estimated Funding Gap: {format_currency(funding_gap)}",
        f"Estimated Runway (at current burn): {f'{runway_months} months' if runway_months is not None else 'N/A (break-even or missing burn inputs)'}",
    ]

    return {
        "forecast_disclaimer": "Estimated Projections Based on User Assumptions — Not Actual Financial Results",
        "total_initial_investment": initial_inv,
        "available_capital": available_cap,
        "monthly_revenue": monthly_rev,
        "monthly_operating_expenses": monthly_exp,
        "estimated_monthly_profit_or_loss": monthly_profit_loss,
        "calculated_profit_margin_pct": calculated_margin_pct,
        "estimated_break_even_months": effective_breakeven,
        "funding_requirements": funding_req,
        "funding_gap": funding_gap,
        "estimated_cac": est_cac,
        "runway_months": runway_months,
        "feasibility_status": feasibility_status,
        "missing_inputs": missing_inputs,
        "assumptions": assumptions,
        "indicators": indicators,
        "monthly_projection": monthly_projection,
    }
