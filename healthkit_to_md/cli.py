#!/usr/bin/env python3
"""
healthkit-to-md — CLI entrypoint.

Usage:
    python -m healthkit_to_md                          # All categories, last 30 days
    python -m healthkit_to_md --days 7                 # All categories, last 7 days
    python -m healthkit_to_md --category sleep         # Sleep only
    python -m healthkit_to_md --summary --days 1       # One-liner for daily notes
    python -m healthkit_to_md --zip path/to/export.zip # Specific ZIP file
"""

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

from healthkit_to_md.parser import find_latest_export, stream_records
from healthkit_to_md.analyzers import sleep, workouts, heart, activity, respiratory, body
from healthkit_to_md.reporters.markdown import (
    sleep_report, workouts_report, heart_report,
    activity_report, respiratory_report, body_report,
    daily_summary,
)

CATEGORIES = ["sleep", "workouts", "heart", "activity", "respiratory", "body"]

DEFAULT_EXPORT_DIR = Path("exports")
DEFAULT_OUTPUT_DIR = Path("output")


def _collect_records(zip_path: Path) -> dict:
    """Stream all records from the export and bucket them by category."""
    buckets = {cat: [] for cat in CATEGORIES}

    matchers = {
        "sleep": sleep.accepts,
        "workouts": workouts.accepts,
        "heart": heart.accepts,
        "activity": activity.accepts,
        "respiratory": respiratory.accepts,
        "body": body.accepts,
    }

    count = 0
    for record in stream_records(zip_path):
        count += 1
        for cat, matcher in matchers.items():
            if matcher(record):
                buckets[cat].append(record)

    print(f"Parsed {count:,} records total")
    for cat, recs in buckets.items():
        print(f"  {cat}: {len(recs):,} records")

    return buckets


def _run_analysis(buckets: dict, cutoff: date) -> dict:
    """Run all category analyzers."""
    return {
        "sleep": sleep.analyze(buckets["sleep"], cutoff),
        "workouts": workouts.analyze(buckets["workouts"], cutoff),
        "heart": heart.analyze(buckets["heart"], cutoff),
        "activity": activity.analyze(buckets["activity"], cutoff),
        "respiratory": respiratory.analyze(buckets["respiratory"], cutoff),
        "body": body.analyze(buckets["body"], cutoff),
    }


def _write_reports(results: dict, days: int, categories: list, output_dir: Path) -> list:
    """Generate and save markdown reports."""
    generators = {
        "sleep": lambda: sleep_report(results["sleep"], days),
        "workouts": lambda: workouts_report(results["workouts"], days),
        "heart": lambda: heart_report(results["heart"], days),
        "activity": lambda: activity_report(results["activity"], days),
        "respiratory": lambda: respiratory_report(results["respiratory"], days),
        "body": lambda: body_report(results["body"], days),
    }

    written = []
    today = date.today().isoformat()
    for cat in categories:
        if cat not in generators:
            continue
        report_dir = output_dir / cat
        report_dir.mkdir(parents=True, exist_ok=True)
        report_file = report_dir / f"{today}.md"
        content = generators[cat]()
        report_file.write_text(content)
        written.append(report_file)
        print(f"  ✅ {report_file}")

    return written


def main():
    parser = argparse.ArgumentParser(
        prog="healthkit-to-md",
        description="Turn Apple Health exports into AI-readable markdown reports.",
    )
    parser.add_argument(
        "--days", type=int, default=30,
        help="Number of days to analyze (default: 30)",
    )
    parser.add_argument(
        "--category", type=str, default="all",
        help=f"Category to analyze: {', '.join(CATEGORIES)}, or 'all' (default: all)",
    )
    parser.add_argument(
        "--zip", type=str, default=None,
        help="Path to Apple Health export ZIP (default: latest in ./exports/)",
    )
    parser.add_argument(
        "--output", type=str, default=str(DEFAULT_OUTPUT_DIR),
        help="Output directory for reports (default: ./output/)",
    )
    parser.add_argument(
        "--summary", action="store_true",
        help="Print a one-liner daily summary instead of full reports",
    )
    args = parser.parse_args()

    # Resolve ZIP path
    if args.zip:
        zip_path = Path(args.zip)
    else:
        zip_path = find_latest_export(DEFAULT_EXPORT_DIR)

    output_dir = Path(args.output)
    cutoff = date.today() - timedelta(days=args.days)
    categories = CATEGORIES if args.category == "all" else [args.category]

    print(f"📦 Export: {zip_path.name}")
    print(f"📅 Period: {cutoff} → {date.today()} ({args.days} days)")
    print(f"📊 Categories: {', '.join(categories)}")
    print()

    buckets = _collect_records(zip_path)
    results = _run_analysis(buckets, cutoff)

    if args.summary:
        target = date.today() - timedelta(days=1)
        line = daily_summary(
            results["sleep"], results["heart"],
            results["activity"], results["workouts"], target,
        )
        print(f"\n📋 {target}: {line}")
    else:
        print("\nGenerating reports:")
        written = _write_reports(results, args.days, categories, output_dir)
        print(f"\n✅ Done: {len(written)} reports generated")

        if "sleep" in categories and results["sleep"]:
            yesterday = date.today() - timedelta(days=1)
            line = daily_summary(
                results["sleep"], results["heart"],
                results["activity"], results["workouts"], yesterday,
            )
            print(f"\n📋 {yesterday}: {line}")


if __name__ == "__main__":
    main()
