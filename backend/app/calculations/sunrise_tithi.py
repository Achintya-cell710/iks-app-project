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
    """Return instantaneous Tithi, not a sunrise observance label."""
    _require_utc(instant_utc, "instant_utc")
    positions = provider.apparent_geocentric_ecliptic_longitudes(instant_utc)
    return tithi_index(positions.sun_longitude_deg, positions.moon_longitude_deg)

def assign_sunrise_tithis(provider: AstronomyProvider, events: SunriseDayEvents) -> SunriseTithiAssignment:
    """Label a local Panchang day by its sunrise Tithi, without festival inference."""
    sunrise, sunset, next_sunrise = events.sunrise_utc, events.sunset_utc, events.next_sunrise_utc
    for value, name in ((sunrise, "sunrise_utc"), (sunset, "sunset_utc"), (next_sunrise, "next_sunrise_utc")):
        _require_utc(value, name)
    if not sunrise < sunset < next_sunrise:
        raise ValueError("Solar events must satisfy sunrise < sunset < next sunrise")
    return SunriseTithiAssignment(
        sunrise_utc=sunrise, sunset_utc=sunset, next_sunrise_utc=next_sunrise,
        udaya_tithi_index=tithi_at(provider, sunrise),
        sunset_tithi_index=tithi_at(provider, sunset),
        next_sunrise_tithi_index=tithi_at(provider, next_sunrise),
    )


class SunriseDayIntervalError(ValueError):
    """The requested instant is outside the sunrise-to-next-sunrise Panchang day."""

    def __init__(self, instant_utc: datetime, events: SunriseDayEvents):
        self.instant_utc = instant_utc
        self.sunrise_utc = events.sunrise_utc
        self.next_sunrise_utc = events.next_sunrise_utc
        super().__init__("at_utc must lie in the half-open interval [sunrise, next_sunrise)")


def require_in_sunrise_day(instant_utc: datetime, events: SunriseDayEvents) -> datetime:
    """Normalize an aware instant to UTC and enforce [sunrise, next sunrise)."""
    _require_utc(instant_utc, "instant_utc")
    instant = instant_utc.astimezone(timezone.utc)
    sunrise, next_sunrise = events.sunrise_utc, events.next_sunrise_utc
    _require_utc(sunrise, "sunrise_utc")
    _require_utc(next_sunrise, "next_sunrise_utc")
    if not sunrise <= instant < next_sunrise:
        raise SunriseDayIntervalError(instant, events)
    return instant
