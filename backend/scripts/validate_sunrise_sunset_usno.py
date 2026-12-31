"""Compare local Skyfield/DE440s sunrise and sunset with USNO's published API.

Run from backend/ after provisioning and independently verifying DE440s:
python scripts/validate_sunrise_sunset_usno.py data/ephemeris/de440s.bsp --sha256 <trusted-sha256>

USNO reports event times to the minute. The comparison is limited to its
sea-level, standard-horizon convention; it is not a comparison with observed
weather-dependent first/last visibility at a specific building or terrain.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider

USNO_URL = "https://aa.usno.navy.mil/api/rstt/oneday"
CITIES = {
    "Pune": (18.5204, 73.8567, "Asia/Kolkata"),
    "Mumbai": (19.0760, 72.8777, "Asia/Kolkata"),
    "Delhi": (28.6139, 77.2090, "Asia/Kolkata"),
    "Bengaluru": (12.9716, 77.5946, "Asia/Kolkata"),
    "Chennai": (13.0827, 80.2707, "Asia/Kolkata"),
}
SEASONAL_DATES = (
    date(2027, 3, 20),  # March equinox season
    date(2027, 6, 21),  # June solstice
    date(2027, 9, 22),  # September equinox season
    date(2027, 12, 21), # December solstice
)


def parse_usno_solar_events(payload: dict, local_date: date, timezone_name: str) -> tuple[datetime, datetime]:
    """Parse named USNO sundata events into aware UTC datetimes."""
    if payload.get("error"):
        raise RuntimeError(f"USNO API error: {payload['error']}")
    try:
        data = payload["properties"]["data"]
        events = data["sundata"]
    except (KeyError, TypeError) as exc:
        raise RuntimeError("USNO response is missing properties.data.sundata") from exc

    found: dict[str, datetime] = {}
    zone = ZoneInfo(timezone_name)
    for event in events:
        phenomenon = str(event.get("phen", "")).strip().lower()
        if phenomenon not in {"rise", "set"}:
            continue
        raw_time = event.get("time")
        if not isinstance(raw_time, str) or raw_time.lower() == "null":
            continue
        try:
            local_event = datetime.combine(local_date, datetime.strptime(raw_time, "%H:%M").time(), tzinfo=zone)
        except ValueError as exc:
            raise RuntimeError(f"Invalid USNO solar event time: {raw_time}") from exc
        if phenomenon in found:
            raise RuntimeError(f"USNO returned duplicate solar {phenomenon} events")
        found[phenomenon] = local_event.astimezone(timezone.utc)

    if set(found) != {"rise", "set"}:
        raise RuntimeError("USNO did not return exactly one sunrise and one sunset")
    if not found["rise"] < found["set"]:
        raise RuntimeError("USNO sunrise/sunset ordering is invalid")
    return found["rise"], found["set"]


def usno_solar_events(local_date: date, latitude: float, longitude: float, timezone_name: str) -> tuple[datetime, datetime]:
    zone = ZoneInfo(timezone_name)
    offset = datetime.combine(local_date, datetime.min.time(), tzinfo=zone).utcoffset()
    if offset is None or offset.total_seconds() % 3600:
        tz_hours = offset.total_seconds() / 3600 if offset else 0
    else:
        tz_hours = int(offset.total_seconds() / 3600)
    params = {
        "date": local_date.isoformat(),
        "coords": f"{latitude:.6f}, {longitude:.6f}",
        "tz": f"{tz_hours:g}",
        "dst": "false",
        "height": "0",
    }
    request = Request(
        USNO_URL + "?" + urlencode(params),
        headers={"User-Agent": "KalaDrushti-Solar-Validation/1.0"},
    )
    with urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return parse_usno_solar_events(payload, local_date, timezone_name)


def difference_seconds(local: datetime, reference: datetime) -> float:
    return (local - reference).total_seconds()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ephemeris", type=Path)
    parser.add_argument("--sha256", required=True, help="Trusted SHA-256 from independently authenticated source")
    parser.add_argument("--tolerance-seconds", type=float, default=90.0,
                        help="Maximum absolute difference; USNO publishes minute-resolution event times")
    parser.add_argument("--cities", nargs="*", choices=sorted(CITIES), default=sorted(CITIES))
    parser.add_argument("--dates", nargs="*", type=date.fromisoformat,
                        default=list(SEASONAL_DATES))
    args = parser.parse_args()
    if not math.isfinite(args.tolerance_seconds) or args.tolerance_seconds <= 0:
        parser.error("--tolerance-seconds must be positive and finite")

    provider = SkyfieldAstronomyProvider.from_file(args.ephemeris, args.sha256)
    results = []
    failures = []
    for city in args.cities:
        latitude, longitude, zone = CITIES[city]
        for local_date in args.dates:
            calculated = provider.sunrise_day(local_date, latitude, longitude, zone)
            reference_rise, reference_set = usno_solar_events(local_date, latitude, longitude, zone)
            for name, actual, reference in (
                ("sunrise", calculated.sunrise_utc, reference_rise),
                ("sunset", calculated.sunset_utc, reference_set),
            ):
                delta = difference_seconds(actual, reference)
                row = {
                    "city": city,
                    "date": local_date.isoformat(),
                    "event": name,
                    "skyfield_utc": actual.isoformat(),
                    "usno_utc_minute_resolution": reference.isoformat(),
                    "difference_seconds": round(delta, 3),
                    "absolute_difference_seconds": round(abs(delta), 3),
                    "tolerance_seconds": args.tolerance_seconds,
                    "pass": abs(delta) <= args.tolerance_seconds,
                }
                results.append(row)
                if not row["pass"]:
                    failures.append(row)
            time.sleep(0.2)

    print(json.dumps({
        "reference": "US Naval Observatory Astronomical Applications API /rstt/oneday",
        "provider": "Skyfield with locally verified JPL DE440s",
        "horizon_convention": "USNO standard sunrise/sunset: solar-centre zenith distance 90.8333 degrees",
        "reference_resolution": "one minute",
        "sample_count": len(results),
        "passed": len(results) - len(failures),
        "failed": len(failures),
        "maximum_absolute_difference_seconds": max(
            (row["absolute_difference_seconds"] for row in results), default=None
        ),
        "results": results,
    }, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
