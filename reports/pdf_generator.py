"""Section 16: Professional Branded PDF Report Generator using ReportLab."""

from pathlib import Path
from typing import Any

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from utils.config import PROJECT_ROOT, get_settings
from utils.helpers import format_currency, sanitize_filename

GENERATED_PDF_DIR = PROJECT_ROOT / "reports" / "generated"

NAVY = colors.HexColor("#0A192F")
BLUE = colors.HexColor("#1D4ED8")
LIGHT_BLUE = colors.HexColor("#EBF4FF")
BORDER = colors.HexColor("#CBD5E1")
TEXT_DARK = colors.HexColor("#0F172A")


def _build_risk_bar_drawing(risk_dimensions: list[dict[str, Any]]) -> Drawing:
    """Create a native ReportLab bar chart of the 8 business risk scores."""
    drawing = Drawing(460, 170)
    chart = VerticalBarChart()
    chart.x = 45
    chart.y = 35
    chart.height = 115
    chart.width = 400
    chart.data = [[float(d["score"]) for d in risk_dimensions]]
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 100
    chart.valueAxis.valueStep = 20
    chart.categoryAxis.categoryNames = [d["category"].replace(" Risk", "") for d in risk_dimensions]
    chart.categoryAxis.labels.boxAnchor = "ne"
    chart.categoryAxis.labels.angle = 25
    chart.categoryAxis.labels.fontSize = 7
    chart.bars[0].fillColor = BLUE
    drawing.add(chart)
    return drawing


def generate_pdf_report(result: dict[str, Any], output_dir: Path | None = None) -> Path:
    """Build a multi-section branded PDF validation report with ReportLab."""
    settings = get_settings()
    out_dir = output_dir or GENERATED_PDF_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    inp = result["startup_input"]
    pred = result["prediction"]
    ai = result["ai_idea_analysis"]
    mkt = result["market_validation"]
    fin = result["financial_analysis"]
    risk = result["risk_assessment"]
    comp = result["competitor_analysis"]
    swot = result["swot_analysis"]
    recs = result["recommendations"]
    readiness = result["readiness_score"]

    slug = sanitize_filename(inp["startup_name"])
    aid = result.get("analysis_id") or "draft"
    pdf_path = out_dir / f"{slug}_analysis_{aid}.pdf"

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "BrandTitle", parent=styles["Heading1"], fontSize=16, textColor=colors.white, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "BrandSub", parent=styles["Normal"], fontSize=9, textColor=LIGHT_BLUE
    )
    h2_style = ParagraphStyle(
        "SectionH2", parent=styles["Heading2"], fontSize=12, textColor=NAVY, spaceBefore=10, spaceAfter=6
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=9.2, textColor=TEXT_DARK, leading=13, spaceAfter=4
    )

    story: list[Any] = []

    # Header Banner
    banner_data = [
        [Paragraph(settings.APP_NAME, title_style)],
        [Paragraph(f"Startup Validation Report: <b>{inp['startup_name']}</b> | Generated: {result['analyzed_at']}", subtitle_style)],
    ]
    banner = Table(banner_data, colWidths=[7.3 * inch])
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("TOPPADDING", (0, 0), (0, 0), 12),
                ("BOTTOMPADDING", (0, 1), (0, 1), 12),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 10))

    # Executive Summary Table
    prob_str = (
        f"{pred['success_probability']:.1f}% ({pred['predicted_outcome_category']})"
        if pred.get("success_probability") is not None
        else f"N/A — {pred.get('predicted_outcome_category')}"
    )
    summary_rows = [
        ["Metric", "Result"],
        ["Startup / Industry / Stage", f"{inp['startup_name']} | {inp['industry']} | {inp['current_startup_stage']}"],
        ["ML Statistical Estimate", prob_str],
        ["Readiness Rubric Score (0-100)", f"{readiness['score']}/100 (Deterministic rubric, not ML probability)"],
        ["Market Attractiveness", mkt["market_attractiveness"]],
        ["Financial Feasibility", fin["feasibility_status"]],
        ["Overall Business Risk", f"{risk['overall_risk_level']} ({risk['overall_risk_score']}/100)"],
    ]
    sum_table = Table(summary_rows, colWidths=[2.3 * inch, 5.0 * inch])
    sum_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.8),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BLUE]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(sum_table)

    # Startup Idea & AI Summary
    story.append(Paragraph("1. Startup Information & Idea Evaluation", h2_style))
    story.append(Paragraph(f"<b>Idea:</b> {inp['startup_idea']}", body_style))
    story.append(Paragraph(f"<b>Problem & Solution:</b> {inp['problem_statement']} -> {inp['proposed_solution']}", body_style))
    story.append(Paragraph(f"<b>AI Analysis Status ({ai['source_label']}):</b> {ai['configuration_message']}", body_style))

    # ML Prediction & Reliability
    story.append(Paragraph("2. Machine Learning Prediction & Reliability", h2_style))
    story.append(Paragraph(pred["explanation"], body_style))
    rel = pred.get("model_reliability", {})
    story.append(
        Paragraph(
            f"<b>Model Reliability:</b> Model={pred.get('model_name') or 'N/A'} | "
            f"ROC-AUC={rel.get('roc_auc', 'N/A')} | F1={rel.get('f1_score', 'N/A')} | "
            f"Brier={rel.get('brier_score', 'N/A')}. {rel.get('domain_note', '')}",
            body_style,
        )
    )

    # Market & Competitor
    story.append(Paragraph("3. Market Validation & Competitor Analysis", h2_style))
    story.append(Paragraph(f"<b>Reliability:</b> {mkt['data_reliability_label']}", body_style))
    story.append(Paragraph(f"<b>Problem-Solution Fit:</b> {mkt['problem_solution_fit']}", body_style))
    story.append(Paragraph(f"<b>Competitor Summary ({comp['data_reliability_label']}):</b> {comp['summary']}", body_style))

    # Financial Feasibility
    story.append(Paragraph("4. Financial Feasibility Analysis", h2_style))
    story.append(Paragraph(f"<i>{fin['forecast_disclaimer']}</i>", body_style))
    fin_rows = [
        ["Initial Investment", format_currency(fin["total_initial_investment"]), "Available Capital", format_currency(fin["available_capital"])],
        ["Monthly Revenue (Est.)", format_currency(fin["monthly_revenue"]), "Monthly Expenses (Est.)", format_currency(fin["monthly_operating_expenses"])],
        ["Monthly Net P/L (Est.)", format_currency(fin["estimated_monthly_profit_or_loss"]), "Funding Gap", format_currency(fin["funding_gap"])],
    ]
    fin_tbl = Table(fin_rows, colWidths=[1.7 * inch, 1.95 * inch, 1.7 * inch, 1.95 * inch])
    fin_tbl.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("BACKGROUND", (0, 0), (0, -1), LIGHT_BLUE),
                ("BACKGROUND", (2, 0), (2, -1), LIGHT_BLUE),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(fin_tbl)

    # Risk Assessment + Chart
    story.append(Paragraph("5. Business Risk Assessment (8 Dimensions)", h2_style))
    story.append(Paragraph(risk["methodology_note"], body_style))
    story.append(_build_risk_bar_drawing(risk["risk_dimensions"]))

    # SWOT Summary
    story.append(Paragraph("6. SWOT Analysis", h2_style))
    swot_rows = [
        ["Strengths", "Weaknesses"],
        [
            Paragraph("<br/>".join(f"- {s}" for s in swot["strengths"][:4]), body_style),
            Paragraph("<br/>".join(f"- {w}" for w in swot["weaknesses"][:4]), body_style),
        ],
        ["Opportunities", "Threats"],
        [
            Paragraph("<br/>".join(f"- {o}" for o in swot["opportunities"][:4]), body_style),
            Paragraph("<br/>".join(f"- {t}" for t in swot["threats"][:4]), body_style),
        ],
    ]
    swot_tbl = Table(swot_rows, colWidths=[3.65 * inch, 3.65 * inch])
    swot_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("BACKGROUND", (0, 2), (-1, 2), BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("TEXTCOLOR", (0, 2), (-1, 2), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(swot_tbl)

    # Recommendations & Final Summary
    story.append(Paragraph("7. Top Prioritized Recommendations", h2_style))
    for rec in recs["prioritized_recommendations"][:6]:
        story.append(
            Paragraph(
                f"<b>[{rec['phase']}] {rec['title']}</b> ({rec['domain']}, Impact: {rec['impact']}): {rec['rationale']}",
                body_style,
            )
        )

    story.append(Paragraph("8. Final Validation Summary & Assumptions", h2_style))
    story.append(Paragraph(result["final_validation_summary"], body_style))

    doc.build(story)
    return pdf_path
