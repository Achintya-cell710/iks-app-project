"""Find and print the next Tithi boundary using the local Skyfield kernel.

Run from backend/:
    python -m scripts.find_next_tithi_boundary data/ephemeris/de440s.bsp

This finds a candidate boundary for subsequent independent JPL Horizons
comparison. It is not itself an independent accuracy test.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider
from app.calculations.tithi import tithi_index


def elongation(provider: SkyfieldAstronomyProvider, instant: datetime) -> float:
    p = provider.apparent_geocentric_ecliptic_longitudes(instant)
    return (p.moon_longitude_deg - p.sun_longitude_deg) % 360.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ephemeris", type=Path)
    parser.add_argument(
        "--start",
        default="2027-03-20T12:00:00+00:00",
        help="ISO-8601 start timestamp with explicit UTC offset",
    )
    parser.add_argument("--max-days", type=int, default=5)
    parser.add_argument("--step-minutes", type=int, default=10)
    args = parser.parse_args()

    if args.max_days < 1 or args.step_minutes < 1:
        parser.error("--max-days and --step-minutes must be positive")

    start = datetime.fromisoformat(args.start.replace("Z", "+00:00"))
    if start.tzinfo is None or start.utcoffset() != timedelta(0):
        parser.error("--start must be timezone-aware UTC")

    provider = SkyfieldAstronomyProvider.from_file(args.ephemeris)
    start = start.astimezone(timezone.utc)
    start_elong = elongation(provider, start)
    starting_tithi = tithi_index(0.0, start_elong)

    # Determine the next 12-degree boundary before scanning. The scan and
    # bisection must use this same forward angular distance.
    target_boundary_elongation = (int(start_elong // 12.0) + 1) * 12.0
    if target_boundary_elongation >= 360.0:
        target_boundary_elongation -= 360.0
    target_unwrapped = (target_boundary_elongation - start_elong) % 360.0

    step = timedelta(minutes=args.step_minutes)
    limit = start + timedelta(days=args.max_days)
    low_time = start
    low_unwrapped = 0.0
    high_time = None
    high_unwrapped = None

    cursor = start + step
    while cursor <= limit:
        current_elong = elongation(provider, cursor)
        # Unwrap the small forward movement relative to the starting elongation.
        current_unwrapped = (current_elong - start_elong) % 360.0
        if current_unwrapped > 180.0:
            raise RuntimeError("Unexpected angular reversal/wrap during boundary scan")
        if current_unwrapped >= target_unwrapped:
            high_time = cursor
            high_unwrapped = current_unwrapped
            break
        low_time = cursor
        low_unwrapped = current_unwrapped
        cursor += step

    if high_time is None or high_unwrapped is None:
        raise RuntimeError("No next Tithi boundary found within search window")

    original_low = low_time
    original_high = high_time

    for _ in range(50):
        if (high_time - low_time).total_seconds() <= 0.05:
            break
        mid_time = low_time + (high_time - low_time) / 2
        mid_elong = elongation(provider, mid_time)
        mid_unwrapped = (mid_elong - start_elong) % 360.0
        if mid_unwrapped < target_unwrapped:
            low_time = mid_time
            low_unwrapped = mid_unwrapped
        else:
            high_time = mid_time
            high_unwrapped = mid_unwrapped

    boundary_time = low_time + (high_time - low_time) / 2
    boundary_positions = provider.apparent_geocentric_ecliptic_longitudes(boundary_time)
    boundary_elongation = (
        boundary_positions.moon_longitude_deg - boundary_positions.sun_longitude_deg
    ) % 360.0

    result = {
        "start_utc": start.isoformat(),
        "start_tithi_index": starting_tithi,
        "target_boundary_elongation_deg": target_boundary_elongation,
        "bracket_start_utc": original_low.isoformat(),
        "bracket_end_utc": original_high.isoformat(),
        "boundary_estimate_utc": boundary_time.isoformat(),
        "sun_longitude_deg": boundary_positions.sun_longitude_deg,
        "moon_longitude_deg": boundary_positions.moon_longitude_deg,
        "elongation_deg": boundary_elongation,
        "tithi_index_at_estimate": tithi_index(
            boundary_positions.sun_longitude_deg,
            boundary_positions.moon_longitude_deg,
        ),
        "initial_bracket_width_seconds": (original_high - original_low).total_seconds(),
        "final_bracket_width_seconds": (high_time - low_time).total_seconds(),
        "note": "Skyfield-derived candidate only; compare this exact epoch with JPL Horizons before treating it as validated.",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
