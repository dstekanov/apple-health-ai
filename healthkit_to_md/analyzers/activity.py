"""Activity analyzer — steps, distance, flights climbed, exercise time."""

from collections import defaultdict
from datetime import date


STEPS_TYPE = "HKQuantityTypeIdentifierStepCount"
DISTANCE_TYPE = "HKQuantityTypeIdentifierDistanceWalkingRunning"
FLIGHTS_TYPE = "HKQuantityTypeIdentifierFlightsClimbed"
EXERCISE_TYPE = "HKQuantityTypeIdentifierAppleExerciseTime"
STAND_TYPE = "HKQuantityTypeIdentifierAppleStandTime"

_ACCEPTED_TYPES = {STEPS_TYPE, DISTANCE_TYPE, FLIGHTS_TYPE, EXERCISE_TYPE, STAND_TYPE}


def accepts(record: dict) -> bool:
    """Return True if the record is an activity metric."""
    return record["kind"] == "record" and record["type"] in _ACCEPTED_TYPES


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze activity records into daily summaries.

    Returns: {date: {steps, distance_km, flights, exercise_min, stand_min}}
    """
    daily = defaultdict(lambda: {
        "steps": 0, "distance_km": 0.0, "flights": 0,
        "exercise_min": 0.0, "stand_min": 0.0,
    })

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

        if r["type"] == STEPS_TYPE:
            daily[d]["steps"] += int(val)
        elif r["type"] == DISTANCE_TYPE:
            unit = r.get("unit", "mi")
            km = val * 1.60934 if "mi" in unit else val
            daily[d]["distance_km"] += km
        elif r["type"] == FLIGHTS_TYPE:
            daily[d]["flights"] += int(val)
        elif r["type"] == EXERCISE_TYPE:
            daily[d]["exercise_min"] += val
        elif r["type"] == STAND_TYPE:
            daily[d]["stand_min"] += val

    result = {}
    for d in sorted(daily.keys()):
        data = daily[d]
        data["distance_km"] = round(data["distance_km"], 2)
        data["exercise_min"] = round(data["exercise_min"], 1)
        result[d] = data

    return result
