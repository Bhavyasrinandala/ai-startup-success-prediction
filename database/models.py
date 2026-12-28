"""Normalized SQLAlchemy ORM tables for startup validation and history."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class StartupSubmission(Base):
    """Stores Sections A-F user-submitted startup inputs."""

    __tablename__ = "startup_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # Section A: Basic Startup Information
    startup_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    startup_idea: Mapped[str] = mapped_column(Text, nullable=False)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    business_category: Mapped[str] = mapped_column(String(120), nullable=False)
    startup_location: Mapped[str] = mapped_column(String(150), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    founding_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_startup_stage: Mapped[str] = mapped_column(String(60), nullable=False)

    # Full Sections A-F structured JSON (preserves optional/nullable fields cleanly)
    raw_input_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    analyses: Mapped[list["StartupAnalysis"]] = relationship(
        back_populates="submission",
        cascade="all, delete-orphan",
    )


class StartupAnalysis(Base):
    """Master validation analysis record uniting all evaluation modules."""

    __tablename__ = "startup_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    submission_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_submissions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    readiness_score: Mapped[float] = mapped_column(Float, nullable=False)
    market_attractiveness: Mapped[str] = mapped_column(String(80), nullable=False)
    ai_idea_summary_json: Mapped[str] = mapped_column(Text, nullable=False)
    market_analysis_json: Mapped[str] = mapped_column(Text, nullable=False)
    competitor_analysis_json: Mapped[str] = mapped_column(Text, nullable=False)
    swot_analysis_json: Mapped[str] = mapped_column(Text, nullable=False)
    validation_summary: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_report_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, index=True)

    submission: Mapped["StartupSubmission"] = relationship(back_populates="analyses")
    prediction: Mapped[Optional["PredictionResultRecord"]] = relationship(
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )
    financial: Mapped[Optional["FinancialResultRecord"]] = relationship(
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )
    risk: Mapped[Optional["RiskAssessmentRecord"]] = relationship(
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )
    recommendation_record: Mapped[Optional["RecommendationRecord"]] = relationship(
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )
    history_entries: Mapped[list["AnalysisHistory"]] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
    )


class PredictionResultRecord(Base):
    """Stores ML prediction output, calibrated probabilities, and SHAP factors."""

    __tablename__ = "prediction_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_analyses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    model_status: Mapped[str] = mapped_column(String(50), nullable=False)
    evidence_sufficient: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    predicted_outcome_category: Mapped[str] = mapped_column(String(120), nullable=False)
    success_probability: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    failure_probability: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    analysis: Mapped["StartupAnalysis"] = relationship(back_populates="prediction")


class FinancialResultRecord(Base):
    """Stores financial feasibility calculations and assumptions."""

    __tablename__ = "financial_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_analyses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    total_initial_investment: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_revenue: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_expenses: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_net_profit_loss: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    funding_gap: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    feasibility_status: Mapped[str] = mapped_column(String(100), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    analysis: Mapped["StartupAnalysis"] = relationship(back_populates="financial")


class RiskAssessmentRecord(Base):
    """Stores transparent business risk evaluation across 8 dimensions."""

    __tablename__ = "risk_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_analyses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    overall_risk_level: Mapped[str] = mapped_column(String(40), nullable=False)
    overall_risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    analysis: Mapped["StartupAnalysis"] = relationship(back_populates="risk")


class RecommendationRecord(Base):
    """Stores prioritized business recommendations and phased action plan."""

    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_analyses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    analysis: Mapped["StartupAnalysis"] = relationship(back_populates="recommendation_record")


class AnalysisHistory(Base):
    """Indexable analysis history log for fast listing, auditing, and reporting."""

    __tablename__ = "analysis_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("startup_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    startup_name: Mapped[str] = mapped_column(String(200), nullable=False)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    stage: Mapped[str] = mapped_column(String(60), nullable=False)
    readiness_score: Mapped[float] = mapped_column(Float, nullable=False)
    success_probability: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    overall_risk_level: Mapped[str] = mapped_column(String(40), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, index=True)

    analysis: Mapped["StartupAnalysis"] = relationship(back_populates="history_entries")
