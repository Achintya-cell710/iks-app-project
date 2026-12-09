"""Nakshatra calculations from the Moon's sidereal ecliptic longitude."""

import math

from app.calculations.angles import normalize_degrees


NAKSHATRA_COUNT = 27
NAKSHATRA_SPAN_DEG = 360.0 / NAKSHATRA_COUNT


def nakshatra_index(moon_sidereal_longitude_deg: float) -> int:
    """Return the 1-based nakshatra index (1 through 27).

    The input must be the Moon's sidereal ecliptic longitude in degrees,
    normalized to the ayanamsha/convention selected by the project.

    This function does not calculate the Moon's astronomical position or
    decide which nakshatra is active at local sunrise.
    """
    longitude = normalize_degrees(moon_sidereal_longitude_deg)

    return math.floor(longitude / NAKSHATRA_SPAN_DEG) + 1
