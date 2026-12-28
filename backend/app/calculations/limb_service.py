"""Composable tropical Tithi, Yoga and Karana calculations.

Nakshatra is intentionally excluded until an approved sidereal convention
and matching ephemeris adapter are available.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from app.astronomy.provider import AstronomyProvider
from app.calculations.angular_transitions import AngularBoundary, next_equal_arc_boundary
from app.calculations.karana import karana_index
from app.calculations.karana_names import karana_name_from_index
from app.calculations.panchang_service import TithiCalculation
from app.calculations.sunrise_tithi import assign_sunrise_tithis, require_in_sunrise_day, tithi_at
from app.calculations.tithi_transitions import TithiBoundary, next_tithi_boundary
from app.calculations.yoga import yoga_index

@dataclass(frozen=True, slots=True)
class ExtendedLimbCalculation:
    local_date: date
    current_tithi_index: int
    udaya_tithi_index: int
    sunset_tithi_index: int
    next_sunrise_tithi_index: int
    tropical_yoga_index: int
    current_karana_index: int
    current_karana_name: str
    next_tithi_boundary: TithiBoundary
    next_tropical_yoga_boundary: AngularBoundary
    next_karana_boundary: AngularBoundary
    sunrise_utc: datetime
    sunset_utc: datetime
    next_sunrise_utc: datetime

def calculate_extended_limbs(provider: AstronomyProvider, *, local_date: date,
    latitude_deg: float, longitude_deg: float, timezone_name: str,
    at_utc: datetime) -> ExtendedLimbCalculation:
    if at_utc.tzinfo is None or at_utc.utcoffset() is None:
        raise ValueError("at_utc must be timezone-aware")
    at=at_utc.astimezone(timezone.utc)
    solar=provider.sunrise_day(local_date,latitude_deg,longitude_deg,timezone_name)
    at=require_in_sunrise_day(at,solar)
    day=assign_sunrise_tithis(provider,solar)
    def positions(instant):
        return provider.apparent_geocentric_ecliptic_longitudes(instant)
    current=positions(at)
    current_tithi=tithi_at(provider,at)
    current_karana=karana_index(current.sun_longitude_deg,current.moon_longitude_deg)
    current_yoga=yoga_index(current.sun_longitude_deg,current.moon_longitude_deg)
    tithi_boundary=next_tithi_boundary(provider,at)
    yoga_boundary=next_equal_arc_boundary(
        lambda instant: (positions(instant).sun_longitude_deg+positions(instant).moon_longitude_deg)%360.0,
        at,segment_count=27)
    karana_boundary=next_equal_arc_boundary(
        lambda instant: (positions(instant).moon_longitude_deg-positions(instant).sun_longitude_deg)%360.0,
        at,segment_count=60)
    return ExtendedLimbCalculation(
        local_date=local_date,current_tithi_index=current_tithi,
        udaya_tithi_index=day.udaya_tithi_index,
        sunset_tithi_index=day.sunset_tithi_index,
        next_sunrise_tithi_index=day.next_sunrise_tithi_index,
        tropical_yoga_index=current_yoga,current_karana_index=current_karana,
        current_karana_name=karana_name_from_index(current_karana),
        next_tithi_boundary=tithi_boundary,next_tropical_yoga_boundary=yoga_boundary,
        next_karana_boundary=karana_boundary,sunrise_utc=solar.sunrise_utc,
        sunset_utc=solar.sunset_utc,next_sunrise_utc=solar.next_sunrise_utc)
