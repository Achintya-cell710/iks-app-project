"""Traditional Karana naming from the sequential half-Tithi position.

This mapping is independent of ephemeris and sunrise conventions. The
sequence follows the conventional 60 half-Tithi cycle: Kimstughna first,
seven repeating movable Karanas for positions 2–57, then Shakuni,
Chatushpada and Naga for positions 58–60.
"""
from app.calculations.angles import normalize_degrees
from app.calculations.karana import karana_index

MOVABLE_KARANAS = (
    "Bava",
    "Balava",
    "Kaulava",
    "Taitila",
    "Gara",
    "Vanija",
    "Vishti",
)
FIXED_KARANAS = {
    1: "Kimstughna",
    58: "Shakuni",
    59: "Chatushpada",
    60: "Naga",
}


def karana_name_from_index(index: int) -> str:
    """Return the traditional name for a 1-based half-Tithi index."""
    if isinstance(index, bool) or not isinstance(index, int) or not 1 <= index <= 60:
        raise ValueError("Karana index must be an integer from 1 through 60")
    if index in FIXED_KARANAS:
        return FIXED_KARANAS[index]
    return MOVABLE_KARANAS[(index - 2) % len(MOVABLE_KARANAS)]


def karana_name(sun_longitude_deg: float, moon_longitude_deg: float) -> str:
    """Return Karana name from compatible geocentric ecliptic longitudes."""
    sun = normalize_degrees(sun_longitude_deg)
    moon = normalize_degrees(moon_longitude_deg)
    return karana_name_from_index(karana_index(sun, moon))
