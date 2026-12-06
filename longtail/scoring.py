"""Risk scoring over the signal set."""

from __future__ import annotations

from .signals import Signal

BANDS = [
    (25, "LOW RISK", "Structure looks sound; residual risk is mostly market risk."),
    (50, "MODERATE RISK", "Tradable with care; named weaknesses deserve position-size respect."),
    (75, "HIGH RISK", "Multiple structural red flags; treat as speculation only."),
    (100, "CRITICAL RISK", "Severe structural risk; capital preservation argues for avoidance."),
]


def score_signals(signals: list[Signal]) -> dict:
    total_weight = sum(s.weight for s in signals)
    available = [s for s in signals if s.available]
    available_weight = sum(s.weight for s in available)
    if available_weight == 0:
        return {
            "risk_score": None,
            "band": "INSUFFICIENT DATA",
            "band_note": "No signal could be computed from fetched data.",
            "coverage_pct": 0.0,
            "points": 0.0,
            "available_weight": 0.0,
            "total_weight": total_weight,
        }
    points = sum(s.points or 0.0 for s in available)
    score = round(points / available_weight * 100, 1)
    band, note = next((b, n) for cap, b, n in BANDS if score <= cap)
    return {
        "risk_score": score,
        "band": band,
        "band_note": note,
        "coverage_pct": round(available_weight / total_weight * 100, 1),
        "points": points,
        "available_weight": available_weight,
        "total_weight": total_weight,
    }
