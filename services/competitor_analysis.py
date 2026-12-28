"""Section 11: Competitor Analysis Module (never invents competitor names or pricing)."""

from typing import Any


def analyze_competitors(startup_input: dict[str, Any]) -> dict[str, Any]:
    """Analyze user-supplied competitor entries or return preliminary research guidance."""
    structured = startup_input.get("competitors") or []
    raw_text = (startup_input.get("existing_competitors") or "").strip()
    advantage = startup_input["competitive_advantage"].strip()

    if structured:
        analyzed_entries = []
        for comp in structured:
            name = comp["name"].strip()
            pricing = comp.get("pricing")
            analyzed_entries.append(
                {
                    "name": name,
                    "product_or_service": comp.get("product_or_service") or "User-provided competitor",
                    "target_audience": comp.get("target_audience") or startup_input["target_audience"],
                    "pricing": pricing if pricing else "Not Verified / Not Provided",
                    "strengths": comp.get("strengths") or "Not specified by user",
                    "weaknesses": comp.get("weaknesses") or "Not specified by user",
                    "differentiation_opportunity": f"Position against {name} using: {advantage}",
                    "source": "User-Provided Competitor Input",
                }
            )
        return {
            "analysis_status": "verified_from_user_inputs",
            "data_reliability_label": "Based on User-Provided Competitor Information (External Web Scraping Disabled)",
            "competitor_count": len(analyzed_entries),
            "competitors": analyzed_entries,
            "summary": f"Analyzed {len(analyzed_entries)} user-documented competitor(s) against stated competitive advantage.",
            "research_suggestions": [
                "Verify live competitor pricing tiers and enterprise SLAs directly on vendor pricing pages.",
                "Audit 20+ recent customer reviews (G2/Capterra/TrustRadius) to confirm stated competitor weaknesses.",
            ],
        }

    # Parse comma-separated competitor names ONLY if user actually typed names, without inventing details
    parsed_names = [
        item.strip()
        for item in raw_text.split(",")
        if item.strip() and item.strip().lower() not in {"none", "n/a", "na", "unknown"}
    ]
    if parsed_names:
        entries = [
            {
                "name": cname,
                "product_or_service": "Listed by user (details pending verification)",
                "target_audience": startup_input["target_audience"],
                "pricing": "Not Verified",
                "strengths": "Pending primary research",
                "weaknesses": "Pending primary research",
                "differentiation_opportunity": f"Differentiate via: {advantage}",
                "source": "User-Provided Competitor List",
            }
            for cname in parsed_names[:10]
        ]
        return {
            "analysis_status": "preliminary_user_list",
            "data_reliability_label": "Preliminary Analysis from User-Named Competitors (No Invented Pricing/Market Share)",
            "competitor_count": len(entries),
            "competitors": entries,
            "summary": f"Identified {len(entries)} user-listed competitor name(s). Pricing, strengths, and weaknesses require verification.",
            "research_suggestions": [
                "Document exact pricing plans, target segment overlap, and feature gaps for each listed competitor.",
                "Identify indirect/substitute workflows (spreadsheets, agencies, internal tooling).",
            ],
        }

    return {
        "analysis_status": "preliminary_no_competitors_listed",
        "data_reliability_label": "Preliminary Analysis — No Verified Competitor Data Provided",
        "competitor_count": 0,
        "competitors": [],
        "summary": (
            "No specific competitors were supplied, and live external competitor scraping is not configured. "
            "No competitor names, pricing, or market shares were fabricated."
        ),
        "research_suggestions": [
            "Identify 3-5 direct and indirect competitors serving your target audience.",
            "Compare onboarding friction, public pricing tiers, and feature coverage in a battlecard.",
            "Interview target buyers on what tools or manual workarounds they currently pay for.",
        ],
    }
