"""Exploratory Data Analysis (Plotly HTML + Matplotlib PNG) and Quality Report."""

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.config import PROJECT_ROOT
from utils.logger import get_logger

logger = get_logger(__name__)

CLEANED_CSV_PATH = PROJECT_ROOT / "dataset" / "processed" / "startups_cleaned.csv"
SUMMARY_JSON_PATH = PROJECT_ROOT / "dataset" / "processed" / "preprocessing_summary.json"
EDA_DIR = PROJECT_ROOT / "reports" / "eda"
QUALITY_REPORT_PATH = PROJECT_ROOT / "documentation" / "DATASET_QUALITY_REPORT.md"

NAVY = "#0A192F"
BLUE = "#1D4ED8"
TEAL = "#0EA5E9"
RED = "#DC2626"
SLATE = "#64748B"


def _save_pair(fig_mpl: plt.Figure, fig_pl: go.Figure, stem: str, out_dir: Path) -> dict[str, str]:
    png_path = out_dir / f"{stem}.png"
    html_path = out_dir / f"{stem}.html"
    fig_mpl.tight_layout()
    fig_mpl.savefig(png_path, dpi=150, bbox_inches="tight")
    plt.close(fig_mpl)
    fig_pl.write_html(str(html_path), include_plotlyjs="cdn")
    return {
        "png": str(png_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "html": str(html_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
    }


def generate_eda_and_quality_report(
    cleaned_csv_path: Path | None = None,
    summary_json_path: Path | None = None,
    eda_dir: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Any]:
    """Generate 8 EDA charts and dataset quality report."""
    csv_path = cleaned_csv_path or CLEANED_CSV_PATH
    sum_path = summary_json_path or SUMMARY_JSON_PATH
    out_dir = eda_dir or EDA_DIR
    rep_path = report_path or QUALITY_REPORT_PATH

    out_dir.mkdir(parents=True, exist_ok=True)
    rep_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path, low_memory=False)
    summary = json.loads(sum_path.read_text(encoding="utf-8"))
    artifacts: dict[str, dict[str, str]] = {}

    # 1. Industry distribution
    top_ind = df["market"].dropna().value_counts().head(15).sort_values()
    fig_m, ax = plt.subplots(figsize=(9, 5))
    top_ind.plot(kind="barh", ax=ax, color=BLUE)
    ax.set_title("Top 15 Startup Industries")
    ax.set_xlabel("Startup Count")
    fig_p = px.bar(x=top_ind.values, y=top_ind.index, orientation="h", title="Top 15 Startup Industries")
    artifacts["industry_distribution"] = _save_pair(fig_m, fig_p, "01_industry_distribution", out_dir)

    # 2. Country distribution
    top_ctry = df["country_code"].dropna().value_counts().head(15).sort_values()
    fig_m, ax = plt.subplots(figsize=(9, 5))
    top_ctry.plot(kind="barh", ax=ax, color=NAVY)
    ax.set_title("Top 15 Countries by Startup Count")
    ax.set_xlabel("Startup Count")
    fig_p = px.bar(x=top_ctry.values, y=top_ctry.index, orientation="h", title="Top 15 Countries by Startup Count")
    artifacts["country_distribution"] = _save_pair(fig_m, fig_p, "02_country_distribution", out_dir)

    # 3. Funding distribution
    valid_f = df["funding_total_usd"].dropna()
    valid_f = valid_f[valid_f > 0]
    log10_f = np.log10(valid_f)
    fig_m, ax = plt.subplots(figsize=(9, 5))
    ax.hist(log10_f, bins=40, color=TEAL, edgecolor="white")
    ax.set_title("Funding Distribution (log10 USD)")
    ax.set_xlabel("log10(Funding Total USD)")
    ax.set_ylabel("Count")
    fig_p = px.histogram(x=log10_f, nbins=40, title="Funding Distribution (log10 USD)")
    artifacts["funding_distribution"] = _save_pair(fig_m, fig_p, "03_funding_distribution", out_dir)

    # 4. Survival & closure outcomes
    oc = df["outcome_category"].value_counts()
    cmap = {"active_unknown": TEAL, "successful": BLUE, "failed_closed": RED, "unknown_status": SLATE}
    fig_m, ax = plt.subplots(figsize=(8, 5))
    oc.plot(kind="bar", ax=ax, color=[cmap.get(k, SLATE) for k in oc.index])
    ax.set_title("Startup Outcome Distribution")
    ax.set_ylabel("Count")
    ax.tick_params(axis="x", rotation=20)
    fig_p = px.bar(x=oc.index, y=oc.values, color=oc.index, title="Startup Outcome Distribution")
    artifacts["survival_closure_patterns"] = _save_pair(fig_m, fig_p, "04_survival_closure_patterns", out_dir)

    # 5. Funding vs business outcomes
    fo = df[df["funding_total_usd"].notna() & (df["funding_total_usd"] > 0)].copy()
    fo["log10_funding"] = np.log10(fo["funding_total_usd"])
    order = [o for o in ["successful", "failed_closed", "active_unknown", "unknown_status"] if o in fo["outcome_category"].unique()]
    fig_m, ax = plt.subplots(figsize=(9, 5))
    ax.boxplot([fo.loc[fo["outcome_category"] == o, "log10_funding"].values for o in order], tick_labels=order, patch_artist=True)
    ax.set_title("Funding (log10 USD) vs. Business Outcome")
    ax.set_ylabel("log10(Funding Total USD)")
    fig_p = px.box(fo, x="outcome_category", y="log10_funding", color="outcome_category", title="Funding vs. Outcome")
    artifacts["funding_vs_outcomes"] = _save_pair(fig_m, fig_p, "05_funding_vs_outcomes", out_dir)

    # 6. Industry-wise outcomes
    labeled = df[df["outcome_category"].isin(["successful", "failed_closed"])].copy()
    top12 = labeled["market"].dropna().value_counts().head(12).index
    ind_out = labeled[labeled["market"].isin(top12)].groupby(["market", "outcome_category"]).size().unstack(fill_value=0)
    ind_out["total"] = ind_out.sum(axis=1)
    ind_out = ind_out.sort_values("total")
    pcols = [c for c in ["successful", "failed_closed"] if c in ind_out.columns]
    fig_m, ax = plt.subplots(figsize=(10, 6))
    ind_out[pcols].plot(kind="barh", stacked=True, ax=ax, color=[BLUE, RED])
    ax.set_title("Documented Outcomes by Top 12 Industries")
    ax.set_xlabel("Startup Count")
    fig_p = px.bar(ind_out.reset_index(), y="market", x=pcols, orientation="h", barmode="stack", title="Industry Outcomes")
    artifacts["industry_outcomes"] = _save_pair(fig_m, fig_p, "06_industry_outcomes", out_dir)

    # 7. Startup age analysis
    age_df = df[df["startup_age_years"].notna() & (df["startup_age_years"] <= 40)].copy()
    fig_m, ax = plt.subplots(figsize=(9, 5))
    for cat, col in [("successful", BLUE), ("failed_closed", RED), ("active_unknown", TEAL)]:
        sub = age_df.loc[age_df["outcome_category"] == cat, "startup_age_years"]
        if not sub.empty:
            ax.hist(sub, bins=30, alpha=0.5, density=True, label=cat, color=col)
    ax.set_title("Startup Age Distribution (Snapshot 2015-01-01)")
    ax.set_xlabel("Age (Years)")
    ax.legend()
    fig_p = px.histogram(
        age_df[age_df["outcome_category"].isin(["successful", "failed_closed", "active_unknown"])],
        x="startup_age_years",
        color="outcome_category",
        barmode="overlay",
        histnorm="probability density",
        title="Startup Age Distribution",
    )
    artifacts["startup_age_analysis"] = _save_pair(fig_m, fig_p, "07_startup_age_analysis", out_dir)

    # 8. Correlation heatmap
    corr_cols = [c for c in ["target_success", "log_funding_total_usd", "funding_rounds", "startup_age_years", "days_to_first_funding", "funding_span_days", "category_count", "has_homepage", "seed", "venture", "angel"] if c in labeled.columns]
    corr = labeled[corr_cols].corr(numeric_only=True).round(2)
    fig_m, ax = plt.subplots(figsize=(9, 7))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr_cols)))
    ax.set_yticks(range(len(corr_cols)))
    ax.set_xticklabels(corr_cols, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(corr_cols, fontsize=8)
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig_mpl_cb = fig_m.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    _ = fig_mpl_cb
    ax.set_title("Correlation Heatmap (Documented-Outcome Subset)")
    fig_p = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Correlation Heatmap")
    artifacts["correlation_heatmap"] = _save_pair(fig_m, fig_p, "08_correlation_heatmap", out_dir)

    # Write Quality Report
    raw = summary["raw_shape"]
    cln = summary["cleaned_shape"]
    ml = summary["ml_labeled_shape"]
    dup = summary["duplicates"]
    ml_dist = summary["ml_target_distribution"]
    lines = [
        "# Dataset & Preprocessing Quality Report",
        "",
        "## Source & Provenance",
        "- **Dataset:** Crunchbase Startup Investments Historical Snapshot (`investments_VC.csv`), obtained from public educational mirror `mwirtz946/startup_success_classifier`.",
        "- **Temporal Window:** Founding years bounded `[1950, 2015]`, funding events through `2015-01-01`.",
        "",
        "## Dimensions & Deduplication",
        f"- **Raw CSV:** {raw['rows']:,} rows x {raw['columns']} columns",
        f"- **All-Null Rows Removed:** {dup['all_null_rows_removed']:,} (exact duplicate rows: {dup['exact_duplicate_rows_raw']:,})",
        f"- **Duplicate Permalinks Resolved:** {dup['duplicate_permalinks_deduplicated']}",
        f"- **Cleaned Dataset:** {cln['rows']:,} rows x {cln['columns']} columns",
        f"- **ML Documented-Outcome Dataset:** {ml['rows']:,} rows x {ml['columns']} columns",
        "",
        "## Target Variable & Class Distribution",
        f"- **Successful (`acquired` = 1):** {ml_dist['successful_acquired_1']:,} ({ml_dist['positive_rate_pct']}%)",
        f"- **Failed / Closed (`closed` = 0):** {ml_dist['failed_closed_0']:,} ({100.0 - ml_dist['positive_rate_pct']:.2f}%)",
        f"- **Excluded `operating` / unknown status:** {summary['outcome_distribution_all'].get('active_unknown', 0) + summary['outcome_distribution_all'].get('unknown_status', 0):,} rows (not labeled successful).",
        f"- **Imbalance Ratio:** {ml_dist['imbalance_ratio_majority_to_minority']}:1",
        "",
        "## Data Limitations & Leakage Controls",
        "- Public snapshot omits revenue, employee headcount, founder experience, market size (TAM/SAM/SOM), CAC/LTV, and competitor counts. Missing columns are never fabricated.",
        f"- Excluded leakage columns: {', '.join(summary['excluded_leakage_columns'])}.",
        "- Imputation, scaling, and frequency-thresholded one-hot encoding (`min_frequency=20`) are fit strictly on `X_train`.",
    ]
    rep_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Generated %d EDA charts and quality report at %s", len(artifacts), rep_path)
    return {"artifacts": artifacts, "report_path": str(rep_path)}


if __name__ == "__main__":
    print(json.dumps(generate_eda_and_quality_report(), indent=2))
