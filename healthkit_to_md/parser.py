"""
Streaming Apple Health XML parser.

Memory-efficient: uses iterparse to yield records one at a time.
Handles exports of any size without loading the full XML into memory.
"""

import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Generator


_DATE_FORMATS = ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%d %H:%M:%S")


def parse_datetime(raw: str) -> datetime:
    """Parse Apple Health date strings (with or without timezone)."""
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date: {raw}")


def find_latest_export(directory: Path) -> Path:
    """Find the most recent ZIP file in a directory."""
    zips = sorted(directory.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not zips:
        raise FileNotFoundError(f"No ZIP files found in {directory}")
    return zips[0]


def _open_export_xml(zip_path: Path):
    """Open export.xml from inside the Apple Health ZIP."""
    zf = zipfile.ZipFile(zip_path)
    xml_files = [
        f for f in zf.namelist()
        if f.endswith("export.xml") and not f.endswith("export_cda.xml")
    ]
    if not xml_files:
        zf.close()
        raise ValueError("export.xml not found in ZIP")
    return zf, zf.open(xml_files[0])


def stream_records(zip_path: Path) -> Generator[dict, None, None]:
    """
    Stream health records from an Apple Health export ZIP.

    Yields dicts with keys:
      - kind: "record" or "workout"
      - type: HealthKit type identifier
      - value/unit (for records) or duration_min (for workouts)
      - start, end: datetime objects
      - source: device/app name
    """
    zf, xml_file = _open_export_xml(zip_path)
    try:
        for event, elem in ET.iterparse(xml_file, events=("end",)):
            if elem.tag == "Record":
                attrs = elem.attrib
                try:
                    yield {
                        "kind": "record",
                        "type": attrs.get("type", ""),
                        "value": attrs.get("value", ""),
                        "unit": attrs.get("unit", ""),
                        "start": parse_datetime(attrs["startDate"]),
                        "end": parse_datetime(attrs["endDate"]),
                        "source": attrs.get("sourceName", ""),
                    }
                except (KeyError, ValueError):
                    pass
                elem.clear()
            elif elem.tag == "Workout":
                attrs = elem.attrib
                try:
                    yield {
                        "kind": "workout",
                        "type": attrs.get("workoutActivityType", ""),
                        "duration_min": float(attrs.get("duration", 0)),
                        "start": parse_datetime(attrs["startDate"]),
                        "end": parse_datetime(attrs["endDate"]),
                        "source": attrs.get("sourceName", ""),
                        "attrs": dict(attrs),
                    }
                except (KeyError, ValueError):
                    pass
                elem.clear()
            elif elem.tag not in ("HealthData", "ExportDate", "Me"):
                elem.clear()
    finally:
        xml_file.close()
        zf.close()
