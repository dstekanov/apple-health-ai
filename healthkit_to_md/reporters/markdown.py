"""Markdown report generators for each health category."""

from datetime import date, datetime


def _header(title: str, days: int) -> str:
    return (
        f"# {title} — last {days} days\n"
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    )


def sleep_report(summaries: dict, days: int) -> str:
    """Generate a markdown sleep report with per-night table and stats."""
    from healthkit_to_md.analyzers.sleep import quality_flag

    lines = [_header("Sleep Report", days), ""]
    lines += [
        "| Date | Total | Deep | REM | Core | Bedtime | Wake | Status |",
        "|------|-------|------|-----|------|---------|------|--------|",
    ]

    totals = []
    for d in sorted(summaries.keys(), reverse=True):
        s = summaries[d]
        totals.append(s["total_h"])
        lines.append(
            f"| {d} | {s['total_h']:.1f}h | {s['deep_h']:.1f}h | "
            f"{s['rem_h']:.1f}h | {s['core_h']:.1f}h | "
            f"{s['bedtime']} | {s['wake']} | {quality_flag(s['total_h'])} |"
        )

    if totals:
        avg = sum(totals) / len(totals)
        lines += [
            "",
            "## Stats",
            "",
            f"- **Avg sleep:** {avg:.1f}h",
            f"- **Best night:** {max(totals):.1f}h",
            f"- **Worst night:** {min(totals):.1f}h",
            f"- **Nights < 6h:** {sum(1 for t in totals if t < 6)}",
            f"- **Nights >= 7.5h:** {sum(1 for t in totals if t >= 7.5)}",
            "",
            "## Signals",
            "",
            "- ✅ >= 7.5h — good",
            "- ⚠️ 6–7.5h — watch energy, plan lighter day if consecutive",
            "- 🔴 < 6h — flag: lighter day mandatory",
        ]

    return "\n".join(lines)


def workouts_report(data: dict, days: int) -> str:
    """Generate a markdown workouts report with sessions and weekly summary."""
    lines = [_header("Workouts Report", days), ""]

    sessions = data["sessions"]
    if not sessions:
        lines.append("No workouts recorded in this period.")
        return "\n".join(lines)

    lines += [
        "## Sessions",
        "",
        "| Date | Type | Duration | Time | Source |",
        "|------|------|----------|------|--------|",
    ]
    for s in sessions:
        lines.append(
            f"| {s['date']} | {s['type']} | {s['duration_min']:.0f}min | "
            f"{s['start']}–{s['end']} | {s['source']} |"
        )

    lines += [
        "",
        "## Summary",
        "",
        f"- **Total sessions:** {data['total_sessions']}",
        f"- **Total time:** {data['total_min']:.0f} min ({data['total_min']/60:.1f}h)",
    ]
    for t, c in sorted(data["by_type"].items(), key=lambda x: -x[1]):
        lines.append(f"- **{t}:** {c} sessions")

    if data["by_week"]:
        lines += ["", "## By Week", ""]
        for week in sorted(data["by_week"].keys()):
            ws = data["by_week"][week]
            total = sum(s["duration_min"] for s in ws)
            lines.append(f"- **{week}:** {len(ws)} sessions, {total:.0f} min")

    return "\n".join(lines)


def heart_report(summaries: dict, days: int) -> str:
    """Generate a markdown heart rate report."""
    lines = [_header("Heart Rate Report", days), ""]
    lines += [
        "| Date | Avg HR | Min | Max | Resting | HRV | Samples |",
        "|------|--------|-----|-----|---------|-----|---------|",
    ]

    resting_vals = []
    for d in sorted(summaries.keys(), reverse=True):
        s = summaries[d]
        avg = f"{s['avg_hr']}" if s["avg_hr"] else "—"
        mn = f"{s['min_hr']}" if s["min_hr"] else "—"
        mx = f"{s['max_hr']}" if s["max_hr"] else "—"
        rest = f"{s['resting_hr']:.0f}" if s["resting_hr"] else "—"
        hrv = f"{s['hrv_avg']}" if s["hrv_avg"] else "—"
        lines.append(
            f"| {d} | {avg} | {mn} | {mx} | {rest} | {hrv} | {s['samples']} |"
        )
        if s["resting_hr"]:
            resting_vals.append(s["resting_hr"])

    if resting_vals:
        avg_rest = sum(resting_vals) / len(resting_vals)
        lines += [
            "",
            "## Stats",
            "",
            f"- **Avg resting HR:** {avg_rest:.0f} bpm",
            f"- **Min resting HR:** {min(resting_vals):.0f} bpm",
            f"- **Max resting HR:** {max(resting_vals):.0f} bpm",
        ]

    return "\n".join(lines)


def activity_report(summaries: dict, days: int) -> str:
    """Generate a markdown activity report."""
    lines = [_header("Activity Report", days), ""]
    lines += [
        "| Date | Steps | Distance | Flights | Exercise | Stand |",
        "|------|-------|----------|---------|----------|-------|",
    ]

    step_vals = []
    for d in sorted(summaries.keys(), reverse=True):
        s = summaries[d]
        step_vals.append(s["steps"])
        lines.append(
            f"| {d} | {s['steps']:,} | {s['distance_km']:.1f}km | "
            f"{s['flights']} | {s['exercise_min']:.0f}min | {s['stand_min']:.0f}min |"
        )

    if step_vals:
        avg_steps = sum(step_vals) / len(step_vals)
        lines += [
            "",
            "## Stats",
            "",
            f"- **Avg steps/day:** {avg_steps:,.0f}",
            f"- **Best day:** {max(step_vals):,}",
            f"- **Worst day:** {min(step_vals):,}",
            f"- **Days >= 10k:** {sum(1 for s in step_vals if s >= 10000)}",
        ]

    return "\n".join(lines)


def respiratory_report(summaries: dict, days: int) -> str:
    """Generate a markdown respiratory rate report."""
    lines = [_header("Respiratory Rate Report", days), ""]
    lines += [
        "| Date | Avg | Min | Max | Samples |",
        "|------|-----|-----|-----|---------|",
    ]

    for d in sorted(summaries.keys(), reverse=True):
        s = summaries[d]
        lines.append(
            f"| {d} | {s['avg']} | {s['min']} | {s['max']} | {s['samples']} |"
        )

    vals = [s["avg"] for s in summaries.values()]
    if vals:
        lines += [
            "",
            "## Stats",
            "",
            f"- **Avg rate:** {sum(vals)/len(vals):.1f} breaths/min",
            f"- **Range:** {min(vals):.1f} – {max(vals):.1f}",
        ]

    return "\n".join(lines)


def body_report(data: dict, days: int) -> str:
    """Generate a markdown body measurements report."""
    entries = data.get("entries", [])
    lines = [_header("Body Measurements", days), ""]

    if not entries:
        lines.append("No body measurements recorded in this period.")
        return "\n".join(lines)

    lines += [
        "| Date | Metric | Value | Source |",
        "|------|--------|-------|--------|",
    ]
    for e in entries:
        unit = "kg" if e["metric"] == "weight_kg" else "cm"
        lines.append(
            f"| {e['date']} | {e['metric']} | {e['value']} {unit} | {e['source']} |"
        )

    return "\n".join(lines)


def daily_summary(
    sleep_data: dict,
    heart_data: dict,
    activity_data: dict,
    workout_data: dict,
    target_date: date,
) -> str:
    """Generate a one-liner health summary for a specific date."""
    parts = []

    if target_date in sleep_data:
        s = sleep_data[target_date]
        parts.append(f"Sleep: {s['total_h']:.1f}h (Deep {s['deep_h']:.1f}h, REM {s['rem_h']:.1f}h)")

    if target_date in heart_data:
        h = heart_data[target_date]
        if h["resting_hr"]:
            parts.append(f"HR rest: {h['resting_hr']:.0f}")

    if target_date in activity_data:
        a = activity_data[target_date]
        parts.append(f"Steps: {a['steps']:,}")

    day_workouts = [s for s in workout_data.get("sessions", []) if s["date"] == target_date]
    if day_workouts:
        w_parts = [f"{w['type']} {w['duration_min']:.0f}min" for w in day_workouts]
        parts.append(f"Workout: {', '.join(w_parts)}")

    return " | ".join(parts) if parts else "No data"
