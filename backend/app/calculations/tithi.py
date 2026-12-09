"""Tithi calculations from Sun and Moon ecliptic longitudes."""

import math

from app.calculations.angles import normalize_degrees


def tithi_index(sun_longitude_deg: float, moon_longitude_deg: float) -> int:
    """Return the 1-based tithi index (1 through 30).

    Both longitudes must use the same coordinate system and reference frame.
    This function only performs the angular calculation; it does not obtain
    ephemeris positions or determine the local Panchang day.

    The elongation is (Moon - Sun) modulo 360 degrees. Each tithi spans
    12 degrees of elongation.
    """
    sun = normalize_degrees(sun_longitude_deg)
    moon = normalize_degrees(moon_longitude_deg)
    elongation = (moon - sun) % 360.0

    return math.floor(elongation / 12.0) + 1
