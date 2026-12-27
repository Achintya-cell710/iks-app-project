"""Reusable equal-arc boundary search for angular Panchang limbs.

The caller supplies a longitude function in an already-approved coordinate
convention. This module deliberately does not choose an ayanamsha or convert
tropical positions to sidereal positions.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math
from typing import Callable

@dataclass(frozen=True, slots=True)
class AngularBoundary:
    instant_utc: datetime
    from_index: int
    to_index: int
    boundary_longitude_deg: float

def next_equal_arc_boundary(
    longitude_at: Callable[[datetime], float],
    start_utc: datetime,
    *,
    segment_count: int,
    scan_step: timedelta = timedelta(minutes=20),
    tolerance: timedelta = timedelta(seconds=1),
    max_search: timedelta = timedelta(days=3),
) -> AngularBoundary:
    """Find the next equal-segment longitude boundary and refine its time."""
    if start_utc.tzinfo is None or start_utc.utcoffset() is None:
        raise ValueError("start_utc must be timezone-aware")
    start = start_utc.astimezone(timezone.utc)
    if isinstance(segment_count, bool) or not isinstance(segment_count, int) or segment_count < 1:
        raise ValueError("segment_count must be a positive integer")
    if scan_step <= timedelta(0) or tolerance <= timedelta(0) or max_search <= timedelta(0):
        raise ValueError("scan_step, tolerance and max_search must be positive")
    if max_search > timedelta(days=20):
        raise ValueError("max_search must not exceed 20 days")

    width = 360.0 / segment_count
    initial = float(longitude_at(start)) % 360.0
    if not math.isfinite(initial):
        raise ValueError("longitude must be finite")
    from_index = math.floor(initial / width) + 1
    target = from_index * width
    target_delta = target - initial
    if target_delta <= 1e-12:
        target += width
        target_delta += width

    def forward_delta(a: float, b: float) -> float:
        delta = (b - a) % 360.0
        if delta > 180.0:
            raise ValueError("Angular position moved backwards or samples are discontinuous")
        return delta

    lo = start
    lo_phase = 0.0
    lo_angle = initial
    elapsed = timedelta(0)
    hi = None
    while elapsed < max_search:
        step = min(scan_step, max_search - elapsed)
        candidate = lo + step
        angle = float(longitude_at(candidate)) % 360.0
        if not math.isfinite(angle):
            raise ValueError("longitude must be finite")
        phase = lo_phase + forward_delta(lo_angle, angle)
        if phase >= target_delta:
            hi = candidate
            break
        lo, lo_phase, lo_angle = candidate, phase, angle
        elapsed += step
    if hi is None:
        raise ValueError("No angular boundary found within max_search")

    left, right = lo, hi
    while right - left > tolerance:
        mid = left + (right - left) / 2
        mid_angle = float(longitude_at(mid)) % 360.0
        if not math.isfinite(mid_angle):
            raise ValueError("longitude must be finite")
        phase = lo_phase + forward_delta(lo_angle, mid_angle)
        if phase >= target_delta:
            right = mid
        else:
            left = mid
    return AngularBoundary(
        instant_utc=right,
        from_index=((from_index - 1) % segment_count) + 1,
        to_index=(from_index % segment_count) + 1,
        boundary_longitude_deg=target % 360.0,
    )
