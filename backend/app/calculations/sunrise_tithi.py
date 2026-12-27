"""Sunrise-based Panchang day assignment, separate from live Current Tithi."""
from dataclasses import dataclass
from datetime import datetime, timezone

from app.astronomy.models import SunriseDayEvents
from app.astronomy.provider import AstronomyProvider
from app.calculations.tithi import tithi_index


@dataclass(frozen=True, slots=True)
class SunriseTithiAssignment:
    sunrise_utc: datetime
    sunset_utc: datetime
    next_sunrise_utc: datetime
    udaya_tithi_index: int
    sunset_tithi_index: int
    next_sunrise_tithi_index: int


def _require_utc(value: datetime, field: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    if value.utcoffset().total_seconds() != 0:
        raise ValueError(f"{field} must be expressed in UTC")


def tithi_at(provider: AstronomyProvider, instant_utc: datetime) -> int:
    """Return the instantaneous Tithi index, not a sunrise observance label."""
    _require_utc(instant_utc, "instant_utc")
    positions = provider.apparent_geocentric_ecliptic_longitudes(instant_utc)
    return tithi_index(positions.sun_longitude_deg, positions.moon_longitude_deg)


def assign_sunrise_tithis(
    provider: AstronomyProvider,
    events: SunriseDayEvents,
) -> SunriseTithiAssignment:
    """Label the local Panchang day by the Tithi present at sunrise.

    The assignment deliberately exposes sunset and next-sunrise Tithis too,
    so callers can explain a transition during the day. It does not infer
    festival dates or observance rules.
    """
    sunrise = events.sunrise_utc
    sunset = events.sunset_utc
    next_sunrise = events.next_sunrise_utc
    for value, name in (
        (sunrise, "sunrise_utc"),
        (sunset, "sunset_utc"),
        (next_sunrise, "next_sunrise_utc"),
    ):
        _require_utc(value, name)
    if not sunrise < sunset < next_sunrise:
        raise ValueError("Solar events must satisfy sunrise < sunset < next sunrise")

    return SunriseTithiAssignment(
        sunrise_utc=sunrise,
        sunset_utc=sunset,
        next_sunrise_utc=next_sunrise,
        udaya_tithi_index=tithi_at(provider, sunrise),
        sunset_tithi_index=tithi_at(provider, sunset),
        next_sunrise_tithi_index=tithi_at(provider, next_sunrise),
    )
