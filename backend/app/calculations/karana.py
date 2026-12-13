"""Karana position calculations from Sun and Moon longitudes."""

import math

from app.calculations.angles import normalize_degrees


KARANA_COUNT_PER_LUNAR_CYCLE = 60
KARANA_SPAN_DEG = 360.0 / KARANA_COUNT_PER_LUNAR_CYCLE


def karana_index(sun_longitude_deg: float, moon_longitude_deg: float) -> int:
    """Return the 1-based half-tithi position (1 through 60).

    Each half-tithi spans 6 degrees of Moon-Sun elongation. The returned
    number is the sequential position in a lunar cycle, not a traditional
    Karana name. Traditional naming requires a separate mapping because
    the seven repeating Karana names and four fixed Karana names follow a
    specific sequence rather than sixty unique names.

    Both longitudes must use the same coordinate system and reference frame.
    """
    sun = normalize_degrees(sun_longitude_deg)
    moon = normalize_degrees(moon_longitude_deg)
    elongation = (moon - sun) % 360.0

    return math.floor(elongation / KARANA_SPAN_DEG) + 1
