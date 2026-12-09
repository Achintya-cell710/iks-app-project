"""Yoga calculations from Sun and Moon ecliptic longitudes."""

import math

from app.calculations.angles import normalize_degrees


YOGA_COUNT = 27
YOGA_SPAN_DEG = 360.0 / YOGA_COUNT


def yoga_index(sun_longitude_deg: float, moon_longitude_deg: float) -> int:
    """Return the 1-based yoga index (1 through 27).

    Both inputs must use the same longitude convention and reference frame.
    The calculation divides the normalized sum of the Sun and Moon longitudes
    into 27 equal segments of 13 degrees and 20 arcminutes.

    This function calculates an index only. It does not obtain ephemeris
    positions or determine the yoga active at local sunrise.
    """
    sun = normalize_degrees(sun_longitude_deg)
    moon = normalize_degrees(moon_longitude_deg)
    combined_longitude = (sun + moon) % 360.0

    return math.floor(combined_longitude / YOGA_SPAN_DEG) + 1
