"""Time-based lunar phase boundary search using an injected astronomy provider.

This service computes tropical Tithi boundaries only. It does not select
sidereal conventions, name festivals, or assign sunrise/Udaya observances.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math

from app.astronomy.provider import AstronomyProvider
from app.calculations.angles import normalize_degrees
from app.calculations.tithi import tithi_index


@dataclass(frozen=True, slots=True)
class TithiBoundary:
    instant_utc: datetime
    from_index: int
    to_index: int
    elongation_deg: float


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("instant must be timezone-aware")
    return value.astimezone(timezone.utc)


def _elongation(provider: AstronomyProvider, instant: datetime) -> float:
    positions = provider.apparent_geocentric_ecliptic_longitudes(instant)
    return normalize_degrees(positions.moon_longitude_deg - positions.sun_longitude_deg)


def next_tithi_boundary(
    provider: AstronomyProvider,
    start_utc: datetime,
    *,
    scan_step: timedelta = timedelta(minutes=30),
    tolerance: timedelta = timedelta(seconds=1),
    max_search: timedelta = timedelta(days=3),
) -> TithiBoundary:
    """Find the next 12-degree elongation boundary after start_utc.

    Coarse forward samples bracket the next crossing; bisection refines its
    UTC time. The search is limited to one revolution of elongation, which is
    safely longer than one Tithi but prevents ambiguous multi-cycle unwraps.
    """
    start = _utc(start_utc)
    if scan_step <= timedelta(0) or tolerance <= timedelta(0) or max_search <= timedelta(0):
        raise ValueError("scan_step, tolerance and max_search must be positive")
    if max_search > timedelta(days=20):
        raise ValueError("max_search must not exceed 20 days")

    initial = _elongation(provider, start)
    from_index = tithi_index(0.0, initial)
    target = (math.floor(initial / 12.0) + 1) * 12.0
    target_delta = target - initial

    left = start
    left_phase = 0.0
    elapsed = timedelta(0)
    right = None
    right_phase = None

    while elapsed < max_search:
        step = min(scan_step, max_search - elapsed)
        candidate = left + step
        raw = _elongation(provider, candidate)
        delta = (raw - _elongation(provider, left)) % 360.0
        if delta > 180.0:
            raise ValueError("Elongation moved backwards or provider samples are discontinuous")
        candidate_phase = left_phase + delta
        if candidate_phase >= target_delta:
            right, right_phase = candidate, candidate_phase
            break
        left, left_phase, elapsed = candidate, candidate_phase, elapsed + step

    if right is None:
        raise ValueError("No Tithi boundary found within max_search")

    lo, hi = left, right
    while hi - lo > tolerance:
        mid = lo + (hi - lo) / 2
        mid_phase = (_elongation(provider, mid) - initial) % 360.0
        if mid_phase >= target_delta:
            hi = mid
        else:
            lo = mid

    return TithiBoundary(
        instant_utc=hi,
        from_index=from_index,
        to_index=(from_index % 30) + 1,
        elongation_deg=target % 360.0,
    )
