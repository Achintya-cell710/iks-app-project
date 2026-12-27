"""Compare Skyfield DE440s geocentric apparent ecliptic longitudes with JPL Horizons.

Run from backend/:
  python scripts/validate_horizons.py data/ephemeris/de440s.bsp \
      --sha256 <independently-verified-sha256>

The script is intentionally opt-in: it requires an already provisioned,
checksum-verified local kernel and calls the official JPL Horizons API for
independent reference values. It does not run in normal CI because Horizons
is an external service. It compares the apparent geocentric ecliptic-of-date
longitude (Horizons quantity 31) for the Sun and Moon at several epochs.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider

HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
TARGETS = {"sun": "10", "moon": "301"}
DEFAULT_EPOCHS = (
    "2026-12-13T00:00:00Z",
    "2027-03-20T12:00:00Z",
    "2027-06-21T12:00:00Z",
    "2027-09-22T12:00:00Z",
    "2027-12-21T12:00:00Z",
)
# Quantity 31: observer ecliptic longitude and latitude (apparent, ecliptic of date).
# Center 500@399 is the Earth geocenter.
ANGLE_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)")


def parse_horizons_result(payload: dict) -> tuple[float, float]:
    if payload.get("error"):
        raise RuntimeError(f"Horizons API error: {payload['error']}")
    result = payload.get("result", "")
    match = re.search(r"\$\$SOE\s*(.*?)\s*\$\$EOE", result, re.S)
    if not match:
        raise RuntimeError("Horizons response did not contain an ephemeris data block")
    rows = [line.strip() for line in match.group(1).splitlines() if line.strip()]
    if not rows:
        raise RuntimeError("Horizons response contained no ephemeris rows")
    # Horizons CSV output starts with a timestamp field, followed by the
    # requested longitude and latitude columns for quantity 31.
    fields = [part.strip() for part in rows[0].split(",")]
    numeric = []
    for field in fields[1:]:
        try:
            numeric.append(float(field))
        except ValueError:
            continue
    if len(numeric) < 2 or not all(math.isfinite(v) for v in numeric[:2]):
        raise RuntimeError(f"Could not parse Horizons longitude/latitude row: {rows[0]}")
    return numeric[0] % 360.0, numeric[1]


def horizons_position(target: str, instant: datetime) -> tuple[float, float]:
    stop = instant + timedelta(minutes=1)
    params = {
        "format": "json",
        "COMMAND": f"'{target}'",
        "OBJ_DATA": "'NO'",
        "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": "'500@399'",
        "START_TIME": f"'{instant:%Y-%m-%d %H:%M}'",
        "STOP_TIME": f"'{stop:%Y-%m-%d %H:%M}'",
        "STEP_SIZE": "'1m'",
        "QUANTITIES": "'31'",
    }
    request = Request(HORIZONS_URL + "?" + urlencode(params), headers={"User-Agent": "KalaDrishti-Validation/1.0"})
    with urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return parse_horizons_result(payload)


def angular_difference(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ephemeris", type=Path)
    parser.add_argument("--sha256", required=True, help="Trusted SHA-256 from independently authenticated source")
    parser.add_argument("--times", nargs="*", default=list(DEFAULT_EPOCHS))
    parser.add_argument("--tolerance-arcsec", type=float, default=5.0)
    args = parser.parse_args()
    if args.tolerance_arcsec <= 0 or not math.isfinite(args.tolerance_arcsec):
        parser.error("--tolerance-arcsec must be a positive finite number")

    provider = SkyfieldAstronomyProvider.from_file(args.ephemeris, args.sha256)
    rows = []
    failures = []
    for value in args.times:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if instant.tzinfo is None or instant.utcoffset() != timedelta(0):
            parser.error(f"Epoch must be timezone-aware UTC: {value}")
        instant = instant.astimezone(timezone.utc)
        local = provider.apparent_geocentric_ecliptic_longitudes(instant)
        for body, target in TARGETS.items():
            reference_lon, reference_lat = horizons_position(target, instant)
            local_lon = getattr(local, f"{body}_longitude_deg")
            difference_arcsec = angular_difference(local_lon, reference_lon) * 3600.0
            row = {
                "instant_utc": instant.isoformat(),
                "body": body,
                "skyfield_longitude_deg": local_lon,
                "horizons_longitude_deg": reference_lon,
                "horizons_latitude_deg": reference_lat,
                "difference_arcsec": difference_arcsec,
                "tolerance_arcsec": args.tolerance_arcsec,
                "pass": difference_arcsec <= args.tolerance_arcsec,
            }
            rows.append(row)
            if not row["pass"]:
                failures.append(row)
            time.sleep(0.25)  # be polite to the public Horizons service

    print(json.dumps({"reference": "NASA/JPL Horizons", "kernel": "DE440s",
                      "samples": rows, "passed": len(rows) - len(failures),
                      "failed": len(failures)}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
