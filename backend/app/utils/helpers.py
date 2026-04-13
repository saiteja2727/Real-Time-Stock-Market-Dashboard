from typing import Any


def format_inr(value: Any) -> str:
    """Format a number in Indian currency format (Crores/Lakhs)."""
    if value is None:
        return "N/A"
    num = float(value)
    if abs(num) >= 1e12:
        return f"₹{num/1e7:.0f} Cr" if num >= 1e7 else f"₹{num:.2f}"
    if abs(num) >= 1e7:
        return f"₹{num/1e7:.2f} Cr"
    if abs(num) >= 1e5:
        return f"₹{num/1e5:.2f} L"
    return f"₹{num:,.2f}"


def safe_float(val: Any, default: float = 0.0) -> float:
    try:
        if val is None:
            return default
        return float(val)
    except (TypeError, ValueError):
        return default


def safe_int(val: Any, default: int = 0) -> int:
    try:
        if val is None:
            return default
        return int(float(val))
    except (TypeError, ValueError):
        return default
