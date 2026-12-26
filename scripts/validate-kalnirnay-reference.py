#!/usr/bin/env python3
"""Validate the research-only Kalnirnay 2027 transcription fixture.

This checks structure and transcription consistency only. It does NOT verify
Panchang astronomy, interpret printed time notation, or establish observance dates.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

WEEKDAYS_MR = {
    0: "सोम", 1: "मंगल", 2: "बुध", 3: "गुरु",
    4: "शुक्र", 5: "शनि", 6: "रवि",
}
MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
REQUIRED = (
    "date", "weekday", "tithi", "tithi_end", "nakshatra",
    "nakshatra_end", "yoga", "yoga_end", "karana", "karana_end",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "json_file", nargs="?",
        default="data/kalnirnay-2027-reference.json",
        help="path to the reference JSON (default: %(default)s)",
    )
    args = parser.parse_args()
    path = Path(args.json_file)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read valid JSON from {path}: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    months = data.get("months")
    if not isinstance(months, list) or len(months) != 12:
        errors.append("months must contain exactly 12 month objects")
        months = months if isinstance(months, list) else []

    seen_dates: set[str] = set()
    row_count = 0
    verified_count = 0
    months_with_rows = 0

    for expected_month, month in enumerate(months, start=1):
        if not isinstance(month, dict):
            errors.append(f"month slot {expected_month}: expected an object")
            continue
        if month.get("month") != expected_month:
            errors.append(f"month slot {expected_month}: month number mismatch")
        if expected_month <= 12 and month.get("month_name") != MONTH_NAMES[expected_month - 1]:
            errors.append(f"month {expected_month}: month_name mismatch")

        entries = month.get("entries")
        if not isinstance(entries, list):
            errors.append(f"month {expected_month}: entries must be an array")
            continue
        if entries:
            months_with_rows += 1

        for index, entry in enumerate(entries, start=1):
            row_count += 1
            label = f"month {expected_month}, row {index}"
            if not isinstance(entry, dict):
                errors.append(f"{label}: expected an object")
                continue
            missing = [field for field in REQUIRED if not isinstance(entry.get(field), str) or not entry[field].strip()]
            if missing:
                errors.append(f"{label}: missing/non-string fields: {', '.join(missing)}")
                continue

            try:
                parsed = date.fromisoformat(entry["date"])
            except ValueError:
                errors.append(f"{label}: invalid ISO date {entry['date']!r}")
                continue
            if parsed.year != 2027 or parsed.month != expected_month:
                errors.append(f"{label}: date {entry['date']} is outside 2027 month {expected_month}")
            if entry["date"] in seen_dates:
                errors.append(f"{label}: duplicate date {entry['date']}")
            seen_dates.add(entry["date"])

            expected_weekday = WEEKDAYS_MR[parsed.weekday()]
            if entry["weekday"] != expected_weekday:
                errors.append(
                    f"{label}: weekday {entry['weekday']!r} does not match "
                    f"{entry['date']} (expected {expected_weekday!r})"
                )

            if entry.get("review") == "independently_verified":
                verified_count += 1
            elif not entry.get("review"):
                errors.append(f"{label}: review status must be explicit")

    progress = data.get("extraction_progress", {})
    if progress.get("transcribed_rows") != row_count:
        errors.append(
            f"extraction_progress.transcribed_rows={progress.get('transcribed_rows')!r} "
            f"but actual rows={row_count}"
        )
    if progress.get("verified_rows") != verified_count:
        errors.append(
            f"extraction_progress.verified_rows={progress.get('verified_rows')!r} "
            f"but independently verified rows={verified_count}"
        )
    if progress.get("months_with_transcription") != months_with_rows:
        errors.append(
            "extraction_progress.months_with_transcription does not match populated months"
        )

    print(f"Rows: {row_count}; independently verified: {verified_count}; "
          f"months with entries: {months_with_rows}/12")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("PASS: structural and date-consistency checks only.")
    print("NOTE: this does not validate source-photo accuracy or Panchang calculations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
