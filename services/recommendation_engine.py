"""Section 13: Prioritized AI Business Recommendation Engine & Phased Action Plan."""

from typing import Any


def generate_business_recommendations(
    startup_input: dict[str, Any],
    market: dict[str, Any],
    financial: dict[str, Any],
    risk: dict[str, Any],
    competitor: dict[str, Any],
    ai_idea: dict[str, Any],
) -> dict[str, Any]:
    """Produce prioritized recommendations across 9 domains and a 3-phase action plan."""
    items: list[dict[str, Any]] = []

    def _add(
        domain: str,
        title: str,
        rationale: str,
        impact: str,
        feasibility: str,
        urgency: str,
        phase: str,
    ) -> None:
        score_map = {"High": 3, "Medium": 2, "Low": 1}
        priority_score = score_map[impact] * 2 + score_map[feasibility] + score_map[urgency] * 2
        items.append(
            {
                "domain": domain,
                "title": title,
                "rationale": rationale,
                "impact": impact,
                "feasibility": feasibility,
                "urgency": urgency,
                "priority_score": priority_score,
                "phase": phase,
            }
        )

    # 1. Top Startup Improvements / Market Validation
    if startup_input["current_validation_status"] in {"Idea Only", "Unvalidated"} or int(startup_input["existing_customers"]) == 0:
        _add(
            "Market Validation",
            "Run 15-20 paid discovery interviews & a smoke-test landing page",
            f"Current validation status is '{startup_input['current_validation_status']}' with {startup_input['existing_customers']} existing customers.",
            "High",
            "High",
            "High",
            "Immediate Actions (Days 1-30)",
        )
    else:
        _add(
            "Market Validation",
            "Convert early users into documented case studies & retention benchmarks",
            f"Existing traction ({startup_input['existing_customers']} customers) should be codified into ROI proof.",
            "High",
            "High",
            "Medium",
            "Short-Term Actions (Months 2-3)",
        )

    # 2. Product Development
    if startup_input["product_development_status"] in {"Concept", "Wireframe / Prototype"}:
        _add(
            "Product Development",
            "Ship a single-workflow MVP focused exclusively on the primary user pain",
            f"Product is currently at '{startup_input['product_development_status']}'. Avoid feature bloat before pilot feedback.",
            "High",
            "High",
            "High",
            "Immediate Actions (Days 1-30)",
        )
    else:
        _add(
            "Product Development",
            "Instrument activation, time-to-value, and retention telemetry",
            f"Product status '{startup_input['product_development_status']}' requires cohort telemetry to guide roadmap.",
            "High",
            "Medium",
            "Medium",
            "Short-Term Actions (Months 2-3)",
        )

    # 3. Financial & Cost Optimization
    runway = financial.get("runway_months")
    if runway is not None and runway < 9.0:
        _add(
            "Cost Optimization",
            f"Extend runway beyond current {runway} months by deferring non-essential fixed spend",
            "Runway under 9 months leaves limited buffer for GTM iteration.",
            "High",
            "High",
            "High",
            "Immediate Actions (Days 1-30)",
        )
    else:
        _add(
            "Cost Optimization",
            "Establish monthly unit-economic variance tracking (burn vs. milestone)",
            "Disciplined burn allocation preserves optionality ahead of institutional fundraising.",
            "Medium",
            "High",
            "Medium",
            "Short-Term Actions (Months 2-3)",
        )

    # 4. Funding Preparation
    gap = financial.get("funding_gap")
    if gap is not None and gap > 0:
        _add(
            "Funding Preparation",
            f"Prepare a milestone-backed financing plan to close the ${gap:,.0f} funding gap",
            f"Funding requirements exceed available capital by ${gap:,.0f}.",
            "High",
            "Medium",
            "High",
            "Short-Term Actions (Months 2-3)",
        )
    else:
        _add(
            "Funding Preparation",
            "Build a data room with cohort traction and historical benchmark readiness",
            "Prepares the startup for angel/seed diligence when scaling.",
            "Medium",
            "High",
            "Low",
            "Medium-Term Actions (Months 4-6)",
        )

    # 5. Customer Acquisition & Marketing
    _add(
        "Customer Acquisition",
        f"Launch targeted outbound/partner pilots for {startup_input['target_audience']}",
        f"Concentrate on '{startup_input['customer_segment']}' buyers where '{startup_input['customer_problem_severity']}' severity shortens cycles.",
        "High",
        "High",
        "Medium",
        "Short-Term Actions (Months 2-3)",
    )
    _add(
        "Marketing Strategy",
        f"Position messaging directly around USP: {startup_input['unique_selling_proposition'][:90]}",
        "Clear outcome-oriented messaging improves landing page and outbound reply conversion.",
        "Medium",
        "High",
        "Medium",
        "Immediate Actions (Days 1-30)",
    )

    # 6. Revenue Model
    _add(
        "Revenue Model",
        f"Test pricing tier elasticity within '{startup_input['pricing_strategy']}' ({startup_input['revenue_model']})",
        "Validating willingness-to-pay early prevents underpricing and margin compression.",
        "High",
        "Medium",
        "Medium",
        "Short-Term Actions (Months 2-3)",
    )

    # 7. Competitor & Risk Reduction
    top_risk = max(risk["risk_dimensions"], key=lambda d: d["score"])
    _add(
        "Risk Reduction",
        f"Mitigate top risk: {top_risk['category']} ({top_risk['severity']})",
        top_risk["mitigation_strategy"],
        "High",
        "Medium",
        "High" if top_risk["severity"] in {"Critical", "High"} else "Medium",
        "Immediate Actions (Days 1-30)" if top_risk["severity"] in {"Critical", "High"} else "Short-Term Actions (Months 2-3)",
    )

    if competitor["competitor_count"] == 0:
        _add(
            "Top Startup Improvements",
            "Complete a verified 5-competitor pricing and positioning matrix",
            "No direct competitor data was provided; competitive positioning requires primary verification.",
            "Medium",
            "High",
            "Medium",
            "Medium-Term Actions (Months 4-6)",
        )
    else:
        _add(
            "Top Startup Improvements",
            "Sharpen competitive battlecards against named incumbents",
            f"Leverage '{startup_input['competitive_advantage']}' across the {competitor['competitor_count']} tracked competitor(s).",
            "Medium",
            "High",
            "Medium",
            "Medium-Term Actions (Months 4-6)",
        )

    # Append any AI-suggested recommendations if live LLM ran
    if ai_idea.get("ai_status") == "completed":
        for extra in ai_idea.get("business_development_recommendations", [])[:2]:
            _add(
                "AI Strategy Suggestion",
                str(extra),
                "Generated by configured LLM analyst (requires founder verification).",
                "Medium",
                "Medium",
                "Low",
                "Medium-Term Actions (Months 4-6)",
            )

    items.sort(key=lambda x: x["priority_score"], reverse=True)

    phased_plan = {
        "immediate_actions": [x for x in items if x["phase"].startswith("Immediate")],
        "short_term_actions": [x for x in items if x["phase"].startswith("Short-Term")],
        "medium_term_actions": [x for x in items if x["phase"].startswith("Medium-Term")],
    }

    return {
        "prioritized_recommendations": items,
        "phased_action_plan": phased_plan,
    }
