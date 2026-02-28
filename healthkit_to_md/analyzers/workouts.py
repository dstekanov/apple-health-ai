"""Workouts analyzer — sessions, types, duration, weekly breakdown."""

from collections import defaultdict
from datetime import date


WORKOUT_TYPE_MAP = {
    "HKWorkoutActivityTypeWalking": "Walking",
    "HKWorkoutActivityTypeRunning": "Running",
    "HKWorkoutActivityTypeCycling": "Cycling",
    "HKWorkoutActivityTypeHighIntensityIntervalTraining": "HIIT",
    "HKWorkoutActivityTypeFunctionalStrengthTraining": "Strength",
    "HKWorkoutActivityTypeTraditionalStrengthTraining": "Strength",
    "HKWorkoutActivityTypeOther": "Other",
    "HKWorkoutActivityTypeElliptical": "Elliptical",
    "HKWorkoutActivityTypeCoreTraining": "Core",
    "HKWorkoutActivityTypeYoga": "Yoga",
    "HKWorkoutActivityTypeSwimming": "Swimming",
}


def accepts(record: dict) -> bool:
    """Return True if the record is a workout."""
    return record["kind"] == "workout"


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze workout records.

    Returns: {sessions, by_week, by_type, total_sessions, total_min}
    """
    sessions = []
    for r in records:
        if not accepts(r):
            continue
        if r["start"].date() < cutoff:
            continue

        raw_type = r["type"]
        friendly_type = WORKOUT_TYPE_MAP.get(
            raw_type, raw_type.replace("HKWorkoutActivityType", "")
        )

        sessions.append({
            "date": r["start"].date(),
            "type": friendly_type,
            "duration_min": r["duration_min"],
            "start": r["start"].strftime("%H:%M"),
            "end": r["end"].strftime("%H:%M"),
            "source": r["source"],
        })

    sessions.sort(key=lambda s: (s["date"], s["start"]))

    by_week = defaultdict(list)
    for s in sessions:
        iso = s["date"].isocalendar()
        by_week[f"{iso[0]}-W{iso[1]:02d}"].append(s)

    by_type = defaultdict(int)
    total_min = 0.0
    for s in sessions:
        by_type[s["type"]] += 1
        total_min += s["duration_min"]

    return {
        "sessions": sessions,
        "by_week": dict(by_week),
        "by_type": dict(by_type),
        "total_sessions": len(sessions),
        "total_min": total_min,
    }
