"""Typed values exchanged with astronomy providers.

All instants crossing this boundary are timezone-aware UTC datetimes.
Longitudes are finite degrees in the provider's documented coordinate convention.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math


def _require_utc(value: datetime, field: str) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be a timezone-aware UTC datetime")
    if value.utcoffset() != timedelta(0):
        raise ValueError(f"{field} must have a zero UTC offset")


def _require_longitude(value: float, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a finite number in [0, 360)")
    if not math.isfinite(value) or not 0.0 <= value < 360.0:
        raise ValueError(f"{field} must be a finite number in [0, 360)")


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

    def __post_init__(self) -> None:
        _require_utc(self.instant_utc, "instant_utc")
        _require_longitude(self.sun_longitude_deg, "sun_longitude_deg")
        _require_longitude(self.moon_longitude_deg, "moon_longitude_deg")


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

    def __post_init__(self) -> None:
        _require_utc(self.sunrise_utc, "sunrise_utc")
        _require_utc(self.sunset_utc, "sunset_utc")
        _require_utc(self.next_sunrise_utc, "next_sunrise_utc")
        if not self.sunrise_utc < self.sunset_utc < self.next_sunrise_utc:
            raise ValueError("solar events must satisfy sunrise < sunset < next sunrise")
