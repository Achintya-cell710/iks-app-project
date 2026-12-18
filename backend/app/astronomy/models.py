"""Typed values exchanged with astronomy providers.

All instants crossing this boundary are timezone-aware UTC datetimes.
Longitudes are degrees in the provider's documented coordinate convention.
"""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class GeocentricApparentEclipticLongitudes:
    """Apparent geocentric ecliptic longitudes at one instant.

    Sun and Moon values must share the same equinox/ecliptic and apparent
    geocentric convention. These are tropical longitudes; sidereal conversion
    is a separate, convention-dependent operation and remains unapproved.
    """

    instant_utc: datetime
    sun_longitude_deg: float
    moon_longitude_deg: float


@dataclass(frozen=True, slots=True)
class SunriseDayEvents:
    """Solar events defining one local sunrise-based Panchang day.

    The three instants are UTC-aware. sunrise_utc is the sunrise on the
    requested local Gregorian date; next_sunrise_utc is sunrise on the
    following local Gregorian date in the same IANA timezone.
    """

    sunrise_utc: datetime
    sunset_utc: datetime
    next_sunrise_utc: datetime
