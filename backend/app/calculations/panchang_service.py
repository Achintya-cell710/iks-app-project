"""Composable Tithi calculation service; deliberately convention-neutral.

This service combines the injected ephemeris provider with local sunrise
events. It calculates Tithi/Karana elongation only; sidereal limbs, named
observances and production profile approval remain separate concerns.
"""
from dataclasses import dataclass
from datetime import date, datetime, timezone

from app.astronomy.provider import AstronomyProvider
from app.calculations.karana import karana_index
from app.calculations.karana_names import karana_name_from_index
from app.calculations.sunrise_tithi import assign_sunrise_tithis, require_in_sunrise_day, tithi_at
from app.calculations.tithi_transitions import TithiBoundary, next_tithi_boundary


@dataclass(frozen=True, slots=True)
class TithiCalculation:
    local_date: date
    current_tithi_index: int
    udaya_tithi_index: int
    sunset_tithi_index: int
    next_sunrise_tithi_index: int
    current_karana_index: int
    current_karana_name: str
    next_tithi_boundary: TithiBoundary
    sunrise_utc: datetime
    sunset_utc: datetime
    next_sunrise_utc: datetime


class PanchangCalculationService:
    """Calculate the independently testable Tithi subset from one provider."""

    def __init__(self, provider: AstronomyProvider):
        self._provider = provider

    def calculate_tithi(
        self,
        *,
        local_date: date,
        latitude_deg: float,
        longitude_deg: float,
        timezone_name: str,
        at_utc: datetime,
    ) -> TithiCalculation:
        if at_utc.tzinfo is None or at_utc.utcoffset() is None:
            raise ValueError("at_utc must be timezone-aware")
        at = at_utc.astimezone(timezone.utc)
        solar = self._provider.sunrise_day(
            local_date, latitude_deg, longitude_deg, timezone_name
        )
        at = require_in_sunrise_day(at, solar)
        day = assign_sunrise_tithis(self._provider, solar)
        positions = self._provider.apparent_geocentric_ecliptic_longitudes(at)
        current_tithi = tithi_at(self._provider, at)
        half_tithi = karana_index(
            positions.sun_longitude_deg, positions.moon_longitude_deg
        )
        boundary = next_tithi_boundary(self._provider, at)
        return TithiCalculation(
            local_date=local_date,
            current_tithi_index=current_tithi,
            udaya_tithi_index=day.udaya_tithi_index,
            sunset_tithi_index=day.sunset_tithi_index,
            next_sunrise_tithi_index=day.next_sunrise_tithi_index,
            current_karana_index=half_tithi,
            current_karana_name=karana_name_from_index(half_tithi),
            next_tithi_boundary=boundary,
            sunrise_utc=solar.sunrise_utc,
            sunset_utc=solar.sunset_utc,
            next_sunrise_utc=solar.next_sunrise_utc,
        )
