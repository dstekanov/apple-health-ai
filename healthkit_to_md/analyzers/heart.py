"""Heart rate analyzer — daily avg/min/max, resting HR, HRV."""

from collections import defaultdict
from datetime import date


HEART_RATE_TYPE = "HKQuantityTypeIdentifierHeartRate"
RESTING_HR_TYPE = "HKQuantityTypeIdentifierRestingHeartRate"
HRV_TYPE = "HKQuantityTypeIdentifierHeartRateVariabilitySDNN"
WALKING_HR_TYPE = "HKQuantityTypeIdentifierWalkingHeartRateAverage"

_ACCEPTED_TYPES = {HEART_RATE_TYPE, RESTING_HR_TYPE, HRV_TYPE, WALKING_HR_TYPE}


def accepts(record: dict) -> bool:
    """Return True if the record is a heart-related metric."""
    return record["kind"] == "record" and record["type"] in _ACCEPTED_TYPES


def analyze(records: list[dict], cutoff: date) -> dict:
    """
    Analyze heart rate records into daily summaries.

    Returns: {date: {avg_hr, min_hr, max_hr, resting_hr, hrv_avg, walking_hr, samples}}
    """
    daily_hr = defaultdict(list)
    daily_resting = {}
    daily_hrv = defaultdict(list)
    daily_walking_hr = {}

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

        if r["type"] == HEART_RATE_TYPE:
            daily_hr[d].append(val)
        elif r["type"] == RESTING_HR_TYPE:
            daily_resting[d] = val
        elif r["type"] == HRV_TYPE:
            daily_hrv[d].append(val)
        elif r["type"] == WALKING_HR_TYPE:
            daily_walking_hr[d] = val

    summaries = {}
    all_dates = sorted(set(daily_hr.keys()) | set(daily_resting.keys()))
    for d in all_dates:
        hrs = daily_hr.get(d, [])
        hrvs = daily_hrv.get(d, [])
        summaries[d] = {
            "avg_hr": round(sum(hrs) / len(hrs), 1) if hrs else None,
            "min_hr": round(min(hrs), 1) if hrs else None,
            "max_hr": round(max(hrs), 1) if hrs else None,
            "resting_hr": daily_resting.get(d),
            "hrv_avg": round(sum(hrvs) / len(hrvs), 1) if hrvs else None,
            "walking_hr": daily_walking_hr.get(d),
            "samples": len(hrs),
        }

    return summaries
