"""Section 10: Transparent 8-Dimension Business Risk Assessment."""

from typing import Any


def _severity_from_score(score: float) -> str:
    if score >= 75:
        return "Critical"
    if score >= 55:
        return "High"
    if score >= 35:
        return "Medium"
    return "Low"


def _likelihood_from_score(score: float) -> str:
    if score >= 65:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"


def assess_business_risks(
    startup_input: dict[str, Any],
    financial: dict[str, Any],
    market: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate all 8 risk domains using transparent rule-based scoring."""
    risks: list[dict[str, Any]] = []

    # 1. Financial Risk
    runway = financial.get("runway_months")
    gap = financial.get("funding_gap")
    net_pl = financial.get("estimated_monthly_profit_or_loss")
    if net_pl is None:
        fin_score = 55.0
        fin_basis = "Base 55: monthly revenue/expense data incomplete."
    elif net_pl >= 0 and (gap or 0) == 0:
        fin_score = 20.0
        fin_basis = "Score 20: positive monthly cash flow and zero funding gap."
    elif runway is not None and runway < 6:
        fin_score = 82.0
        fin_basis = f"Score 82: runway ({runway} mo) < 6 months threshold."
    elif runway is not None and runway < 12:
        fin_score = 60.0
        fin_basis = f"Score 60: runway ({runway} mo) between 6 and 12 months."
    else:
        fin_score = 38.0
        fin_basis = "Score 38: moderate capital cushion or unclosed funding gap."
    risks.append({
        "category": "Financial Risk",
        "score": fin_score,
        "severity": _severity_from_score(fin_score),
        "likelihood": _likelihood_from_score(fin_score),
        "description": "Exposure to cash exhaustion, burn-rate overruns, or delayed break-even.",
        "scoring_basis": fin_basis,
        "business_impact": "Forced down-round, operational downsizing, or insolvency before product-market fit.",
        "mitigation_strategy": "Control fixed burn, stage hiring to revenue milestones, and secure 12-18 months runway.",
    })

    # 2. Market Risk
    demand = startup_input["market_demand"]
    severity = startup_input["customer_problem_severity"]
    val_status = startup_input["current_validation_status"]
    mkt_score = 30.0
    if demand == "Low":
        mkt_score += 30.0
    elif demand == "Medium":
        mkt_score += 15.0
    if severity == "Low":
        mkt_score += 20.0
    elif severity == "Medium":
        mkt_score += 10.0
    if val_status in {"Idea Only", "Unvalidated"}:
        mkt_score += 15.0
    mkt_score = min(mkt_score, 95.0)
    risks.append({
        "category": "Market Risk",
        "score": mkt_score,
        "severity": _severity_from_score(mkt_score),
        "likelihood": _likelihood_from_score(mkt_score),
        "description": "Uncertainty around customer willingness-to-pay and problem urgency.",
        "scoring_basis": f"Base 30 + demand({demand}) + severity({severity}) + validation({val_status}).",
        "business_impact": "Slow adoption and elongated sales cycles.",
        "mitigation_strategy": "Run structured customer interviews, smoke tests, and paid pilot programs.",
    })

    # 3. Competition Risk
    comp_intensity = market["competition_intensity"]
    if "High" in comp_intensity:
        comp_score = 70.0
    elif "Moderate" in comp_intensity:
        comp_score = 48.0
    else:
        comp_score = 52.0
    risks.append({
        "category": "Competition Risk",
        "score": comp_score,
        "severity": _severity_from_score(comp_score),
        "likelihood": _likelihood_from_score(comp_score),
        "description": "Pressure from incumbent vendors, substitute workflows, or price competition.",
        "scoring_basis": f"Mapped from competition intensity: {comp_intensity}.",
        "business_impact": "Rising CAC and margin compression.",
        "mitigation_strategy": f"Double down on defensible USP: {startup_input['competitive_advantage'].rstrip('.')}.",
    })

    # 4. Operational Risk
    team_size = int(startup_input["team_size"])
    founders = int(startup_input["number_of_founders"])
    op_score = 25.0 + (25.0 if team_size <= 2 else 10.0 if team_size <= 5 else 0.0) + (15.0 if founders == 1 else 0.0)
    risks.append({
        "category": "Operational Risk",
        "score": op_score,
        "severity": _severity_from_score(op_score),
        "likelihood": _likelihood_from_score(op_score),
        "description": "Execution bottlenecks from lean staffing or single-founder dependency.",
        "scoring_basis": f"Base 25 + team_size({team_size}) + founders({founders}).",
        "business_impact": "Delivery delays and key-person concentration risk.",
        "mitigation_strategy": "Document core processes, automate onboarding, and build redundant operational ownership.",
    })

    # 5. Technology Risk
    dev_status = startup_input["product_development_status"]
    tech_exp = float(startup_input["technical_expertise_rating"])
    tech_score = 20.0 + (30.0 if dev_status in {"Concept", "Wireframe / Prototype"} else 15.0 if dev_status == "MVP" else 0.0)
    if tech_exp < 3:
        tech_score += 25.0
    elif tech_exp < 4:
        tech_score += 10.0
    tech_score = min(tech_score, 95.0)
    risks.append({
        "category": "Technology Risk",
        "score": tech_score,
        "severity": _severity_from_score(tech_score),
        "likelihood": _likelihood_from_score(tech_score),
        "description": "Product build delays, reliability gaps, or technical architecture debt.",
        "scoring_basis": f"Base 20 + product_status({dev_status}) + technical_expertise({tech_exp}/5).",
        "business_impact": "Missed launch windows or customer churn due to product defects.",
        "mitigation_strategy": "Scope a focused MVP, implement automated CI tests, and engage senior technical review.",
    })

    # 6. Management Risk
    founder_exp = float(startup_input["founder_experience_years"])
    biz_exp = float(startup_input["business_experience_rating"])
    mgmt_score = 20.0 + (25.0 if founder_exp < 2 else 10.0 if founder_exp < 5 else 0.0) + (20.0 if biz_exp < 3 else 10.0 if biz_exp < 4 else 0.0)
    risks.append({
        "category": "Management Risk",
        "score": mgmt_score,
        "severity": _severity_from_score(mgmt_score),
        "likelihood": _likelihood_from_score(mgmt_score),
        "description": "Leadership, GTM governance, and financial prioritization experience gaps.",
        "scoring_basis": f"Base 20 + founder_years({founder_exp}) + business_expertise({biz_exp}/5).",
        "business_impact": "Suboptimal capital allocation and slow strategic pivots.",
        "mitigation_strategy": "Recruit domain advisors, establish weekly KPI reviews, and pair technical and commercial leads.",
    })

    # 7. Customer Acquisition Risk
    existing_cust = int(startup_input["existing_customers"])
    cac = startup_input.get("estimated_cac")
    acq_score = 25.0 + (30.0 if existing_cust == 0 else 15.0 if existing_cust < 10 else 0.0) + (15.0 if cac is None else 0.0)
    risks.append({
        "category": "Customer Acquisition Risk",
        "score": acq_score,
        "severity": _severity_from_score(acq_score),
        "likelihood": _likelihood_from_score(acq_score),
        "description": "Uncertainty in repeatable channel economics and customer conversion.",
        "scoring_basis": f"Base 25 + existing_customers({existing_cust}) + cac_known({cac is not None}).",
        "business_impact": "Unsustainable customer acquisition costs or stalled top-of-funnel growth.",
        "mitigation_strategy": "Measure CAC by channel across initial 20-50 customers before scaling paid acquisition.",
    })

    # 8. Scalability Risk
    biz_model = startup_input["business_model"]
    retention = (startup_input.get("customer_retention_info") or "").strip()
    scale_score = 30.0 + (20.0 if "Service" in biz_model or "Consulting" in biz_model else 10.0) + (15.0 if not retention else 0.0)
    risks.append({
        "category": "Scalability Risk",
        "score": scale_score,
        "severity": _severity_from_score(scale_score),
        "likelihood": _likelihood_from_score(scale_score),
        "description": "Ability to grow revenue faster than support and infrastructure costs.",
        "scoring_basis": f"Base 30 + model({biz_model}) + retention_tracked({bool(retention)}).",
        "business_impact": "Margin erosion as customer volume expands.",
        "mitigation_strategy": "Standardize onboarding, track cohort retention, and automate manual delivery steps.",
    })

    overall_score = round(sum(r["score"] for r in risks) / len(risks), 1)
    overall_level = _severity_from_score(overall_score)

    return {
        "methodology_note": (
            "Transparent unweighted average of 8 deterministic rule-scored risk dimensions (0-100 scale: "
            "<35 Low, 35-54 Medium, 55-74 High, >=75 Critical). Every dimension reports its exact scoring basis."
        ),
        "overall_risk_score": overall_score,
        "overall_risk_level": overall_level,
        "risk_dimensions": risks,
    }
