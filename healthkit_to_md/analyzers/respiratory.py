"""Respiratory rate analyzer — daily average trends."""

from collections import defaultdict
from datetime import date


RESPIRATORY_RATE_TYPE = "HKQuantityTypeIdentifierRespiratoryRate"


def accepts(record: dict) -> bool:
    """Return True if the record is a respiratory rate entry."""
    return record["kind"] == "record" and record["type"] == RESPIRATORY_RATE_TYPE


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze respiratory rate records into daily summaries.

    Returns: {date: {avg, min, max, samples}}
    """
    daily = defaultdict(list)

    for r in records:
        if not accepts(r):
            continue
        d = r["start"].date()
        if d < cutoff:
            continue
        try:
            val = float(r["value"])
        except (ValueError, TypeError):
            continue
        daily[d].append(val)

    summaries = {}
    for d in sorted(daily.keys()):
        vals = daily[d]
        summaries[d] = {
            "avg": round(sum(vals) / len(vals), 1),
            "min": round(min(vals), 1),
            "max": round(max(vals), 1),
            "samples": len(vals),
        }

    return summaries
