"""Section 7: Configurable LLM-powered NLP Startup Idea Analysis module."""

import json
from typing import Any

import httpx

from utils.config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)

LLM_SYSTEM_PROMPT = (
    "You are an objective startup diligence analyst. Analyze only the startup information provided. "
    "NEVER invent statistics, market sizes, competitor names, pricing, or financial metrics. "
    "Clearly frame all qualitative insights as AI-generated analytical opinions. "
    "Return valid JSON with exact keys: startup_idea_summary, problem_solution_fit, "
    "target_customer_analysis, usp_analysis, business_model_assessment, market_opportunities (list), "
    "potential_challenges (list), revenue_strategies (list), product_improvements (list), "
    "business_development_recommendations (list)."
)


def _unconfigured_notice(startup_input: dict[str, Any], reason: str) -> dict[str, Any]:
    """Return graceful configuration message without fabricating an LLM analysis."""
    return {
        "ai_status": "unconfigured",
        "provider": get_settings().LLM_PROVIDER,
        "source_label": "Configuration Notice (External LLM API Not Active)",
        "configuration_message": reason,
        "startup_idea_summary": (
            f"User-submitted concept for '{startup_input['startup_name']}' ({startup_input['industry']} / "
            f"{startup_input['current_startup_stage']}): {startup_input['startup_idea']}"
        ),
        "problem_solution_fit": (
            f"Stated problem: {startup_input['problem_statement']} | "
            f"Proposed solution: {startup_input['proposed_solution']} "
            "(External LLM qualitative critique unavailable until LLM_API_KEY is configured)."
        ),
        "target_customer_analysis": (
            f"User-defined target audience: {startup_input['target_audience']} "
            f"(Segment: {startup_input['customer_segment']})."
        ),
        "usp_analysis": f"Stated USP: {startup_input['unique_selling_proposition']}",
        "business_model_assessment": (
            f"Business model: {startup_input['business_model']} | "
            f"Revenue model: {startup_input['revenue_model']} | "
            f"Pricing: {startup_input['pricing_strategy']}."
        ),
        "market_opportunities": [],
        "potential_challenges": [],
        "revenue_strategies": [],
        "product_improvements": [],
        "business_development_recommendations": [],
    }


def analyze_startup_idea_nlp(startup_input: dict[str, Any]) -> dict[str, Any]:
    """Run configurable LLM NLP analysis if credentials are present; else return clear config notice."""
    settings = get_settings()
    provider = settings.LLM_PROVIDER.strip().lower()
    api_key = settings.LLM_API_KEY.strip()

    if provider in {"", "none"} or not api_key:
        return _unconfigured_notice(
            startup_input,
            "External LLM API is not configured. Set LLM_PROVIDER ('openai_compatible' or 'gemini') "
            "and LLM_API_KEY in your .env file to enable live natural-language startup idea critique. "
            "All quantitative ML, market, financial, risk, SWOT, and PDF modules continue to operate locally without paid APIs.",
        )

    user_prompt = json.dumps(
        {
            "startup_name": startup_input["startup_name"],
            "startup_idea": startup_input["startup_idea"],
            "industry": startup_input["industry"],
            "business_category": startup_input["business_category"],
            "stage": startup_input["current_startup_stage"],
            "problem_statement": startup_input["problem_statement"],
            "proposed_solution": startup_input["proposed_solution"],
            "usp": startup_input["unique_selling_proposition"],
            "target_audience": startup_input["target_audience"],
            "customer_segment": startup_input["customer_segment"],
            "business_model": startup_input["business_model"],
            "revenue_model": startup_input["revenue_model"],
            "pricing_strategy": startup_input["pricing_strategy"],
            "product_description": startup_input["product_description"],
        },
        indent=2,
    )

    try:
        if provider == "openai_compatible":
            url = f"{settings.LLM_BASE_URL.rstrip('/')}/chat/completions"
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            body = {
                "model": settings.LLM_MODEL or "gpt-4o-mini",
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": LLM_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
            }
            resp = httpx.post(url, headers=headers, json=body, timeout=30.0)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
        elif provider == "gemini":
            model = settings.LLM_MODEL or "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            body = {
                "contents": [{"parts": [{"text": f"{LLM_SYSTEM_PROMPT}\n\nStartup Input:\n{user_prompt}"}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
            }
            resp = httpx.post(url, json=body, timeout=30.0)
            resp.raise_for_status()
            content = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(content)
        else:
            return _unconfigured_notice(
                startup_input,
                f"Unsupported LLM_PROVIDER '{settings.LLM_PROVIDER}'. Use 'openai_compatible', 'gemini', or 'none'.",
            )

        return {
            "ai_status": "completed",
            "provider": provider,
            "source_label": f"AI-Generated Analytical Opinion ({provider} / {settings.LLM_MODEL})",
            "configuration_message": "External LLM analysis completed. Verify AI-generated opinions against primary customer research.",
            "startup_idea_summary": parsed.get("startup_idea_summary", ""),
            "problem_solution_fit": parsed.get("problem_solution_fit", ""),
            "target_customer_analysis": parsed.get("target_customer_analysis", ""),
            "usp_analysis": parsed.get("usp_analysis", ""),
            "business_model_assessment": parsed.get("business_model_assessment", ""),
            "market_opportunities": parsed.get("market_opportunities", []),
            "potential_challenges": parsed.get("potential_challenges", []),
            "revenue_strategies": parsed.get("revenue_strategies", []),
            "product_improvements": parsed.get("product_improvements", []),
            "business_development_recommendations": parsed.get("business_development_recommendations", []),
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("LLM API call failed (%s): %s", provider, exc)
        return _unconfigured_notice(
            startup_input,
            f"Configured LLM provider '{provider}' could not be reached ({exc.__class__.__name__}). Falling back cleanly without synthetic AI text.",
        )
