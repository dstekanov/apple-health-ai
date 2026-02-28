"""Sleep analyzer — phases, duration, bedtime/wake, quality signals."""

from collections import defaultdict
from datetime import date, timedelta


SLEEP_TYPE = "HKCategoryTypeIdentifierSleepAnalysis"

PHASE_MAP = {
    "HKCategoryValueSleepAnalysisAsleepCore": "Core",
    "HKCategoryValueSleepAnalysisAsleepREM": "REM",
    "HKCategoryValueSleepAnalysisAsleepDeep": "Deep",
    "HKCategoryValueSleepAnalysisAwake": "Awake",
    "HKCategoryValueSleepAnalysisInBed": "InBed",
    "HKCategoryValueSleepAnalysisAsleepUnspecified": "Asleep",
}

COUNTED_PHASES = {"Core", "REM", "Deep", "Asleep"}


def accepts(record: dict) -> bool:
    """Return True if the record is a sleep analysis entry."""
    return record["kind"] == "record" and record["type"] == SLEEP_TYPE


def night_key(record: dict) -> date:
    """Map a sleep record to the night it belongs to (handles post-midnight)."""
    return (record["start"] - timedelta(hours=12)).date()


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze sleep records into per-night summaries.

    Returns: {date: {total_h, core_h, rem_h, deep_h, bedtime, wake}}
    """
    nights = defaultdict(list)
    for r in records:
        if not accepts(r):
            continue
        nk = night_key(r)
        if nk < cutoff:
            continue
        phase = PHASE_MAP.get(r["value"], r["value"])
        duration_min = (r["end"] - r["start"]).total_seconds() / 60
        nights[nk].append({
            "phase": phase,
            "duration_min": duration_min,
            "start": r["start"],
            "end": r["end"],
        })

    summaries = {}
    for d in sorted(nights.keys()):
        segments = nights[d]
        phases = defaultdict(float)
        for s in segments:
            if s["phase"] in COUNTED_PHASES:
                phases[s["phase"]] += s["duration_min"]

        total = sum(phases.values())
        sleep_starts = [s["start"] for s in segments if s["phase"] not in ("InBed", "Awake")]
        sleep_ends = [s["end"] for s in segments if s["phase"] not in ("InBed", "Awake")]

        summaries[d] = {
            "total_h": total / 60,
            "core_h": phases.get("Core", 0) / 60,
            "rem_h": phases.get("REM", 0) / 60,
            "deep_h": phases.get("Deep", 0) / 60,
            "asleep_h": phases.get("Asleep", 0) / 60,
            "bedtime": min(sleep_starts).strftime("%H:%M") if sleep_starts else "?",
            "wake": max(sleep_ends).strftime("%H:%M") if sleep_ends else "?",
        }

    return summaries


def quality_flag(total_h: float) -> str:
    """Return a quality emoji based on total sleep hours."""
    if total_h >= 7.5:
        return "✅"
    elif total_h >= 6.0:
        return "⚠️"
    else:
        return "🔴"
