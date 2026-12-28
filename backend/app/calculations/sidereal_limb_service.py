"""Convention-injected sidereal Nakshatra and Yoga calculations.

No ayanamsha is selected here. Callers must inject a documented,
approved-at-deployment sidereal offset provider. The API remains gated
until the project approves a named convention profile.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math
from typing import Callable

from app.astronomy.provider import AstronomyProvider
from app.calculations.angles import normalize_degrees
from app.calculations.angular_transitions import AngularBoundary, next_equal_arc_boundary
from app.calculations.nakshatra import nakshatra_index
from app.calculations.yoga import yoga_index

AyanamshaAt = Callable[[datetime], float]

@dataclass(frozen=True, slots=True)
class SiderealLimbCalculation:
    nakshatra_index: int
    yoga_index: int
    ayanamsha_deg: float
    next_nakshatra_boundary: AngularBoundary
    next_yoga_boundary: AngularBoundary

def calculate_sidereal_limbs(
    provider: AstronomyProvider,
    at_utc: datetime,
    ayanamsha_at: AyanamshaAt,
    *,
    scan_step: timedelta = timedelta(minutes=20),
    tolerance: timedelta = timedelta(seconds=1),
) -> SiderealLimbCalculation:
    """Calculate sidereal limbs with an explicitly injected ayanamsha model."""
    if at_utc.tzinfo is None or at_utc.utcoffset() is None:
        raise ValueError("at_utc must be timezone-aware")
    start = at_utc.astimezone(timezone.utc)

    def sidereal_positions(instant: datetime) -> tuple[float, float, float]:
        positions = provider.apparent_geocentric_ecliptic_longitudes(instant)
        offset = float(ayanamsha_at(instant))
        if not math.isfinite(offset):
            raise ValueError("ayanamsha must be finite")
        return (
            normalize_degrees(positions.sun_longitude_deg - offset),
            normalize_degrees(positions.moon_longitude_deg - offset),
            offset % 360.0,
        )
    sun, moon, offset = sidereal_positions(start)
    nak = nakshatra_index(moon)
    yoga = yoga_index(sun, moon)
    next_nak = next_equal_arc_boundary(
        lambda instant: sidereal_positions(instant)[1],
        start, segment_count=27, scan_step=scan_step, tolerance=tolerance,
    )
    next_yoga = next_equal_arc_boundary(
        lambda instant: sum(sidereal_positions(instant)[:2]) % 360.0,
        at_utc, segment_count=27, scan_step=scan_step, tolerance=tolerance,
    )
    return SiderealLimbCalculation(
        nakshatra_index=nak,
        yoga_index=yoga,
        ayanamsha_deg=offset,
        next_nakshatra_boundary=next_nak,
        next_yoga_boundary=next_yoga,
    )
