"""Unit tests for the pure Panchang angle calculations."""

import math

import pytest

from app.calculations.angles import normalize_degrees
from app.calculations.nakshatra import NAKSHATRA_SPAN_DEG, nakshatra_index
from app.calculations.tithi import tithi_index


@pytest.mark.parametrize(
    ("angle", "expected"),
    [
        (0.0, 0.0),
        (360.0, 0.0),
        (720.0, 0.0),
        (-10.0, 350.0),
        (370.0, 10.0),
    ],
)
def test_normalize_degrees(angle: float, expected: float) -> None:
    assert normalize_degrees(angle) == pytest.approx(expected)


@pytest.mark.parametrize("angle", [math.nan, math.inf, -math.inf])
def test_normalize_degrees_rejects_non_finite_values(angle: float) -> None:
    with pytest.raises(ValueError, match="finite"):
        normalize_degrees(angle)


def test_tithi_index_at_start_of_cycle() -> None:
    assert tithi_index(100.0, 100.0) == 1


def test_tithi_index_advances_at_twelve_degree_boundary() -> None:
    assert tithi_index(0.0, 12.0) == 2


def test_tithi_index_wraps_across_zero_degrees() -> None:
    assert tithi_index(350.0, 2.0) == 2


def test_tithi_index_reaches_thirtieth_tithi() -> None:
    assert tithi_index(0.0, 359.999) == 30


def test_nakshatra_index_starts_with_first_segment() -> None:
    assert nakshatra_index(0.0) == 1


def test_nakshatra_index_advances_at_segment_boundary() -> None:
    assert nakshatra_index(NAKSHATRA_SPAN_DEG) == 2


def test_nakshatra_index_reaches_twenty_seventh_segment() -> None:
    assert nakshatra_index(26 * NAKSHATRA_SPAN_DEG) == 27


def test_nakshatra_index_wraps_at_360_degrees() -> None:
    assert nakshatra_index(360.0) == 1
