"""Pydantic v2 validation schemas covering Sections A-F and module endpoints."""

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class CompetitorEntry(BaseModel):
    """Optional user-provided competitor entry."""

    name: str = Field(..., min_length=1, max_length=150)
    product_or_service: Optional[str] = Field(default=None, max_length=300)
    target_audience: Optional[str] = Field(default=None, max_length=200)
    pricing: Optional[str] = Field(default=None, max_length=150)
    strengths: Optional[str] = Field(default=None, max_length=500)
    weaknesses: Optional[str] = Field(default=None, max_length=500)


class StartupInputSchema(BaseModel):
    """Complete Sections A-F startup input schema supporting optional fields without fabrication."""

    # Section A: Basic Startup Information
    startup_name: str = Field(..., min_length=2, max_length=200)
    startup_idea: str = Field(..., min_length=10, max_length=3000)
    industry: str = Field(..., min_length=2, max_length=120)
    business_category: str = Field(..., min_length=2, max_length=120)
    startup_location: str = Field(..., min_length=2, max_length=150)
    country: str = Field(..., min_length=2, max_length=100)
    founding_year: Optional[int] = Field(default=None, ge=1950, le=2035)
    current_startup_stage: Literal[
        "Idea", "MVP", "Pre-Seed", "Seed", "Series A", "Series B+", "Growth"
    ] = "Seed"

    # Section B: Idea and Business Model
    problem_statement: str = Field(..., min_length=10, max_length=2000)
    proposed_solution: str = Field(..., min_length=10, max_length=2000)
    unique_selling_proposition: str = Field(..., min_length=5, max_length=1000)
    target_audience: str = Field(..., min_length=2, max_length=300)
    customer_segment: Literal["B2B", "B2C", "B2B2C", "Enterprise", "SMB", "Government / Edu"] = "B2B"
    business_model: str = Field(..., min_length=2, max_length=150)
    revenue_model: str = Field(..., min_length=2, max_length=150)
    pricing_strategy: str = Field(..., min_length=2, max_length=250)
    product_description: str = Field(..., min_length=10, max_length=3000)

    # Section C: Market Information
    target_market: str = Field(..., min_length=2, max_length=300)
    estimated_market_size: Optional[float] = Field(default=None, gt=0)
    market_demand: Literal["Low", "Medium", "High"] = "Medium"
    market_growth_estimate_pct: Optional[float] = Field(default=None, ge=-50, le=500)
    customer_problem_severity: Literal["Low", "Medium", "High", "Critical"] = "High"
    existing_competitors: Optional[str] = Field(default=None, max_length=1000)
    competitors: list[CompetitorEntry] = Field(default_factory=list)
    competitive_advantage: str = Field(..., min_length=3, max_length=1000)

    # Section D: Financial Information (optional numbers preserved as None if unknown)
    initial_investment: Optional[float] = Field(default=None, ge=0)
    available_capital: Optional[float] = Field(default=None, ge=0)
    expected_monthly_revenue: Optional[float] = Field(default=None, ge=0)
    expected_monthly_expenses: Optional[float] = Field(default=None, ge=0)
    funding_requirements: Optional[float] = Field(default=None, ge=0)
    estimated_cac: Optional[float] = Field(default=None, ge=0)
    expected_profit_margin_pct: Optional[float] = Field(default=None, ge=-100, le=100)
    expected_break_even_months: Optional[float] = Field(default=None, ge=1, le=240)

    # Section E: Team Information
    number_of_founders: int = Field(..., ge=1, le=50)
    team_size: int = Field(..., ge=1, le=50000)
    founder_experience_years: float = Field(..., ge=0, le=60)
    technical_expertise_rating: float = Field(..., ge=1, le=5)
    business_experience_rating: float = Field(..., ge=1, le=5)
    team_skills: str = Field(..., min_length=2, max_length=1000)

    # Section F: Customer Traction
    existing_customers: int = Field(..., ge=0, le=100_000_000)
    monthly_customer_growth_pct: Optional[float] = Field(default=None, ge=-100, le=1000)
    product_development_status: Literal[
        "Concept", "Wireframe / Prototype", "MVP", "Beta", "Launched", "Scaling"
    ] = "MVP"
    revenue_generated: Optional[float] = Field(default=None, ge=0)
    customer_retention_info: Optional[str] = Field(default=None, max_length=500)
    current_validation_status: Literal[
        "Idea Only", "Unvalidated", "Waitlist / Surveys", "Pilot / Beta Users", "Paying Customers"
    ] = "Pilot / Beta Users"


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    database_connected: bool
    database_backend: str
    database_status: str
    ml_model_ready: bool
    llm_provider: str
    llm_configured: bool
