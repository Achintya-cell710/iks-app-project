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
    p = provider.apparent_geocentric_ecliptic_longitudes(instant)
    return normalize_degrees(p.moon_longitude_deg - p.sun_longitude_deg)

def next_tithi_boundary(
    provider: AstronomyProvider,
    start_utc: datetime,
    *,
    scan_step: timedelta = timedelta(minutes=30),
    tolerance: timedelta = timedelta(seconds=1),
    max_search: timedelta = timedelta(days=3),
) -> TithiBoundary:
    """Find the next 12-degree elongation boundary after start_utc.

    A coarse scan brackets the next crossing; bisection refines its UTC time.
    Provider longitudes must be apparent geocentric tropical ecliptic-of-date
    values in one consistent frame. This does not itself validate that
    provider convention against an external ephemeris.
    """
    start = _utc(start_utc)
    if scan_step <= timedelta(0) or tolerance <= timedelta(0) or max_search <= timedelta(0):
        raise ValueError("scan_step, tolerance and max_search must be positive")

    initial = _elongation(provider, start)
    from_index = tithi_index(0.0, initial)
    next_boundary = (math.floor(initial / 12.0) + 1) * 12.0
    if next_boundary >= 360.0:
        next_boundary = 360.0

    left = start
    left_raw = initial
    elapsed = timedelta(0)
    right = None
    right_unwrapped = None

    while elapsed < max_search:
        step = min(scan_step, max_search - elapsed)
        candidate = left + step
        raw = _elongation(provider, candidate)
        delta = (raw - left_raw) % 360.0
        if delta > 180.0:
            raise ValueError("Elongation moved backwards or provider samples are discontinuous")
        left_unwrapped = next_boundary - ((next_boundary - (left_raw if left_raw <= next_boundary else left_raw - 360.0)) % 360.0)
        # Keep the scan's unwrapped phase continuous across the 360° wrap.
        current_unwrapped = initial
        total_elapsed = candidate - start
        previous = start
        while previous < candidate:
            sample = min(previous + scan_step, candidate)
            sample_raw = _elongation(provider, sample)
            current_unwrapped += (sample_raw - _elongation(provider, previous)) % 360.0
            previous = sample
        if current_unwrapped >= next_boundary - 1e-10:
            right, right_unwrapped = candidate, current_unwrapped
            break
        left, left_raw, elapsed = candidate, raw, elapsed + step

    if right is None:
        raise ValueError("No Tithi boundary found within max_search")

    # Bisection evaluates phase relative to the initial instant, unwrapping
    # each sample into the forward direction.
    lo, hi = start, right
    while hi - lo > tolerance:
        mid = lo + (hi - lo) / 2
        raw = _elongation(provider, mid)
        phase = initial
        previous = start
        while previous < mid:
            sample = min(previous + scan_step, mid)
            sample_raw = _elongation(provider, sample)
            phase += (sample_raw - _elongation(provider, previous)) % 360.0
            previous = sample
        if phase >= next_boundary:
            hi = mid
        else:
            lo = mid

    boundary_phase = next_boundary % 360.0
    return TithiBoundary(
        instant_utc=hi,
        from_index=from_index,
        to_index=(from_index % 30) + 1,
        elongation_deg=boundary_phase,
    )
