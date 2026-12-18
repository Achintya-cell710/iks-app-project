"""Print reproducible Skyfield longitude/Tithi diagnostics at selected UTC epochs.

Run from backend/:
    python scripts/astronomy_tithi_sensitivity.py data/ephemeris/de440s.bsp

This is a diagnostic aid, not an independent reference test. It reports the
angular distance to the nearest 12-degree Tithi boundary so reference epochs
can be selected deliberately rather than accidentally testing only mid-Tithi.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider
from app.calculations.tithi import tithi_index


SAMPLE_UTC = (
    "2026-12-18T06:00:00+00:00",
    "2027-03-20T12:00:00+00:00",
    "2027-06-21T12:00:00+00:00",
    "2027-09-22T12:00:00+00:00",
    "2027-12-21T12:00:00+00:00",
)


def diagnostics(provider: SkyfieldAstronomyProvider, instant: datetime) -> dict:
    positions = provider.apparent_geocentric_ecliptic_longitudes(instant)
    elongation = (
        positions.moon_longitude_deg - positions.sun_longitude_deg
    ) % 360.0
    tithi = tithi_index(
        positions.sun_longitude_deg,
        positions.moon_longitude_deg,
    )
    lower_boundary = (tithi - 1) * 12.0
    distance_from_lower = (elongation - lower_boundary) % 360.0
    distance_to_nearest = min(distance_from_lower, 12.0 - distance_from_lower)

    return {
        "instant_utc": instant.isoformat(),
        "sun_longitude_deg": positions.sun_longitude_deg,
        "moon_longitude_deg": positions.moon_longitude_deg,
        "elongation_deg": elongation,
        "tithi_index": tithi,
        "distance_to_nearest_tithi_boundary_deg": distance_to_nearest,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ephemeris", type=Path, help="Path to local de440s.bsp")
    parser.add_argument(
        "--times",
        nargs="*",
        default=list(SAMPLE_UTC),
        help="One or more ISO-8601 UTC timestamps with explicit offset",
    )
    args = parser.parse_args()

    provider = SkyfieldAstronomyProvider.from_file(args.ephemeris)
    rows = []
    for value in args.times:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if instant.tzinfo is None or instant.utcoffset() != timezone.utc.utcoffset(instant):
            parser.error(f"Timestamp must be timezone-aware UTC: {value}")
        rows.append(diagnostics(provider, instant.astimezone(timezone.utc)))

    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
