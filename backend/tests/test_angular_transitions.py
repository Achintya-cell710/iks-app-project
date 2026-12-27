"""Tests for reusable equal-arc angular boundary search."""
from datetime import datetime, timedelta, timezone
import pytest
from app.calculations.angular_transitions import next_equal_arc_boundary

START = datetime(2026, 12, 1, tzinfo=timezone.utc)

def linear(initial, rate=0.5):
    def at(instant):
        hours = (instant - START).total_seconds() / 3600
        return (initial + rate * hours) % 360
    return at

def test_nakshatra_segment_boundary():
    width = 360 / 27
    result = next_equal_arc_boundary(linear(width - 0.5), START, segment_count=27)
    expected = START + timedelta(hours=1)
    assert abs((result.instant_utc - expected).total_seconds()) <= 1
    assert (result.from_index, result.to_index) == (1, 2)

def test_yoga_segment_boundary_wraps_at_360():
    result = next_equal_arc_boundary(linear(359.5), START, segment_count=27)
    expected = START + timedelta(hours=1)
    assert abs((result.instant_utc - expected).total_seconds()) <= 1
    assert (result.from_index, result.to_index) == (27, 1)

def test_rejects_naive_start():
    with pytest.raises(ValueError, match="timezone-aware"):
        next_equal_arc_boundary(linear(0), datetime(2026, 12, 1), segment_count=27)

def test_rejects_invalid_segment_count():
    with pytest.raises(ValueError, match="positive integer"):
        next_equal_arc_boundary(linear(0), START, segment_count=0)
