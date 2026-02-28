"""Body measurements analyzer — weight, height."""

from datetime import date


WEIGHT_TYPE = "HKQuantityTypeIdentifierBodyMass"
HEIGHT_TYPE = "HKQuantityTypeIdentifierHeight"

_ACCEPTED_TYPES = {WEIGHT_TYPE, HEIGHT_TYPE}


def accepts(record: dict) -> bool:
    """Return True if the record is a body measurement."""
    return record["kind"] == "record" and record["type"] in _ACCEPTED_TYPES


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze body measurement records.

    Returns: {entries: [{date, metric, value, source}]}
    """
    entries = []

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

        metric = "weight_kg" if r["type"] == WEIGHT_TYPE else "height_cm"

        if r["type"] == WEIGHT_TYPE:
            unit = r.get("unit", "")
            if "lb" in unit:
                val = round(val * 0.453592, 1)
            else:
                val = round(val, 1)
        elif r["type"] == HEIGHT_TYPE:
            unit = r.get("unit", "")
            if "in" in unit:
                val = round(val * 2.54, 1)
            elif "ft" in unit:
                val = round(val * 30.48, 1)
            else:
                val = round(val, 1)

        entries.append({
            "date": d,
            "metric": metric,
            "value": val,
            "source": r["source"],
        })

    entries.sort(key=lambda e: e["date"])
    return {"entries": entries}
