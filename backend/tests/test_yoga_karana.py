"""Unit tests for pure Yoga and Karana position calculations."""

from app.calculations.karana import KARANA_SPAN_DEG, karana_index
from app.calculations.yoga import YOGA_SPAN_DEG, yoga_index


def test_yoga_index_starts_at_one() -> None:
    assert yoga_index(0.0, 0.0) == 1


def test_yoga_index_advances_at_segment_boundary() -> None:
    assert yoga_index(0.0, YOGA_SPAN_DEG) == 2


def test_yoga_index_reaches_twenty_seventh_segment() -> None:
    assert yoga_index(0.0, 26 * YOGA_SPAN_DEG) == 27


def test_yoga_index_wraps_at_360_degrees() -> None:
    # 350 + 25 = 375 degrees; after wrapping this is 15 degrees,
    # safely inside the second yoga segment (avoids a float boundary).
    assert yoga_index(350.0, 25.0) == 2


def test_karana_index_starts_at_one() -> None:
    assert karana_index(0.0, 0.0) == 1


def test_karana_index_advances_at_six_degree_boundary() -> None:
    assert karana_index(0.0, KARANA_SPAN_DEG) == 2


def test_karana_index_reaches_sixtieth_half_tithi() -> None:
    assert karana_index(0.0, 359.999) == 60


def test_karana_index_handles_elongation_wraparound() -> None:
    assert karana_index(350.0, 2.0) == 3
