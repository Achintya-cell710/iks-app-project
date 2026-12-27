"""Regression tests for angular boundary search edge cases."""
from datetime import datetime, timedelta, timezone
import math
import pytest

from app.calculations.angular_transitions import next_equal_arc_boundary

START = datetime(2026, 12, 1, tzinfo=timezone.utc)

def linear(initial, rate=0.5):
    def at(instant):
        hours = (instant - START).total_seconds() / 3600
        return (initial + rate * hours) % 360
    return at

def test_exact_boundary_advances_to_next_segment():
    result = next_equal_arc_boundary(linear(360 / 27), START, segment_count=27)
    assert (result.from_index, result.to_index) == (2, 3)

def test_normalises_non_utc_start_to_utc():
    local = START.astimezone(timezone(timedelta(hours=5, minutes=30)))
    result = next_equal_arc_boundary(linear(360 / 27 - 0.5), local, segment_count=27)
    assert result.instant_utc.tzinfo == timezone.utc

@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_rejects_non_finite_longitude(bad):
    with pytest.raises(ValueError, match="finite"):
        next_equal_arc_boundary(lambda _: bad, START, segment_count=27)

def test_rejects_backwards_motion():
    def backwards(instant):
        hours = (instant - START).total_seconds() / 3600
        return (10.0 - hours) % 360
    with pytest.raises(ValueError, match="moved backwards"):
        next_equal_arc_boundary(backwards, START, segment_count=27)

@pytest.mark.parametrize("kwargs", [
    {"scan_step": timedelta(0)},
    {"tolerance": timedelta(0)},
    {"max_search": timedelta(0)},
    {"max_search": timedelta(days=21)},
])
def test_rejects_invalid_search_limits(kwargs):
    with pytest.raises(ValueError):
        next_equal_arc_boundary(linear(0), START, segment_count=27, **kwargs)
