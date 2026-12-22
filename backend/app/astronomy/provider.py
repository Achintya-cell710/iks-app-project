"""Provider protocol for reproducible astronomical inputs.

The protocol intentionally contains no Skyfield imports. This keeps domain
calculations testable and lets the project replace or compare providers
without changing Panchang services.
"""
from datetime import date, datetime
from typing import Protocol

from app.astronomy.models import (
    GeocentricApparentEclipticLongitudes,
    SunriseDayEvents,
)


class AstronomyProvider(Protocol):
    """Supply geocentric apparent positions and local sunrise-day events."""

    def apparent_geocentric_ecliptic_longitudes(
        self, instant_utc: datetime
    ) -> GeocentricApparentEclipticLongitudes:
        """Return compatible apparent geocentric ecliptic longitudes.

        instant_utc must be timezone-aware and represent UTC. The provider
        must reject unsupported dates and must not silently substitute a
        different ephemeris or coordinate convention.
        """
        ...

    def sunrise_day(
        self,
        local_date: date,
        latitude_deg: float,
        longitude_deg: float,
        timezone_name: str,
    ) -> SunriseDayEvents:
        """Return sunrise, sunset and next sunrise for the requested locale.

        local_date labels the local Gregorian date on which the first
        sunrise occurs. The resulting Panchang day is the half-open interval
        [sunrise, next_sunrise). Coordinates are WGS84 decimal degrees and
        timezone_name is an IANA timezone identifier.
        """
        ...
