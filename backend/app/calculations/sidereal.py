"""Lahiri (Chitrapaksha) sidereal limb calculations.

The provider supplies apparent geocentric tropical ecliptic longitudes of date.
This module converts them using the Lahiri ayanamsha approximation documented
below. The linear rate is the conventional precession rate; a production
reference-validation gate is retained in the API warning until checked against
an independently maintained Panchang/ephemeris implementation.
"""
from datetime import datetime, timezone
import math

# Lahiri ayanamsha at J2000.0 and conventional mean precession rate.
# J2000.0 = 2000-01-01 12:00 TT; using UTC here introduces < 1 second
# of epoch-time error, negligible for the displayed limb indices.
_LAHIRI_J2000_DEG = 23.85675
_PRECESSION_ARCSEC_PER_YEAR = 50.290966
_J2000_UNIX = 946728000.0
_SECONDS_PER_TROPICAL_YEAR = 365.2422 * 86400.0


def lahiri_ayanamsha_deg(instant: datetime) -> float:
    """Return the v1 mean Lahiri ayanamsha in degrees for an aware instant."""
    if not isinstance(instant, datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError("instant must be timezone-aware")
    seconds = instant.astimezone(timezone.utc).timestamp() - _J2000_UNIX
    years = seconds / _SECONDS_PER_TROPICAL_YEAR
    return (_LAHIRI_J2000_DEG + years * _PRECESSION_ARCSEC_PER_YEAR / 3600.0) % 360.0


def sidereal_longitude_deg(tropical_longitude_deg: float, instant: datetime) -> float:
    if isinstance(tropical_longitude_deg, bool) or not isinstance(tropical_longitude_deg, (int, float)):
        raise ValueError("tropical longitude must be finite")
    if not math.isfinite(tropical_longitude_deg):
        raise ValueError("tropical longitude must be finite")
    return (tropical_longitude_deg - lahiri_ayanamsha_deg(instant)) % 360.0


def _segment_index(longitude_deg: float) -> int:
    return math.floor((longitude_deg % 360.0) / (360.0 / 27.0)) + 1


def nakshatra_index(moon_tropical_longitude_deg: float, instant: datetime) -> dict:
    """Return 1-based Nakshatra ordinal and label from Lahiri sidereal Moon."""
    sidereal = sidereal_longitude_deg(moon_tropical_longitude_deg, instant)
    index = _segment_index(sidereal)
    names = (
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
        "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
        "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
        "Shravana", "Dhanishtha", "Shatabhisha", "Purva Bhadrapada",
        "Uttara Bhadrapada", "Revati",
    )
    return {"index": index, "name": names[index - 1], "paksha": None,
            "starts_at": None, "ends_at": None, "is_active": True}


def yoga_index(sun_tropical_longitude_deg: float, moon_tropical_longitude_deg: float, instant: datetime) -> dict:
    """Return 1-based Nitya Yoga ordinal from the sum of Lahiri sidereal longitudes."""
    sun = sidereal_longitude_deg(sun_tropical_longitude_deg, instant)
    moon = sidereal_longitude_deg(moon_tropical_longitude_deg, instant)
    index = _segment_index((sun + moon) % 360.0)
    names = (
        "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
        "Sukarma", "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva",
        "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyana",
        "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla",
        "Brahma", "Indra", "Vaidhriti",
    )
    return {"index": index, "name": names[index - 1], "paksha": None,
            "starts_at": None, "ends_at": None, "is_active": True}
