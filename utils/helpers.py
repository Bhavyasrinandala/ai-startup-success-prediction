"""Safe mathematical, formatting, and filename sanitization helpers."""

import re
from typing import Optional


def safe_divide(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    """Safely divide two optional numbers; return None if missing or denominator <= 0."""
    if numerator is None or denominator is None or denominator <= 0:
        return None
    return numerator / denominator


def format_currency(value: Optional[float]) -> str:
    """Format an optional USD value cleanly without inventing missing values."""
    if value is None:
        return "Not Provided"
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if abs_val >= 1_000_000_000:
        return f"{sign}${abs_val / 1_000_000_000:,.2f}B"
    if abs_val >= 1_000_000:
        return f"{sign}${abs_val / 1_000_000:,.2f}M"
    if abs_val >= 1_000:
        return f"{sign}${abs_val / 1_000:,.1f}K"
    return f"{sign}${abs_val:,.2f}"


def sanitize_filename(name: str) -> str:
    """Sanitize user-supplied startup names for safe filesystem paths."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip().lower()).strip("_")
    return cleaned or "startup_report"
