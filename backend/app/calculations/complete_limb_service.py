"""Compose the independently tested tropical and sidereal Panchang limbs.

The caller must inject the chosen ayanamsha model. This module does not
select a convention profile or expose an API response.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from app.astronomy.provider import AstronomyProvider
from app.calculations.angular_transitions import AngularBoundary
from app.calculations.limb_service import ExtendedLimbCalculation, calculate_extended_limbs
from app.calculations.sidereal_limb_service import AyanamshaAt, SiderealLimbCalculation, calculate_sidereal_limbs

@dataclass(frozen=True, slots=True)
class CompleteLimbCalculation:
    tropical: ExtendedLimbCalculation
    sidereal: SiderealLimbCalculation

def calculate_complete_limbs(
    provider: AstronomyProvider,
    *,
    local_date: date,
    latitude_deg: float,
    longitude_deg: float,
    timezone_name: str,
    at_utc: datetime,
    ayanamsha_at: AyanamshaAt,
) -> CompleteLimbCalculation:
    """Return Tithi/Karana plus convention-injected Nakshatra/Yoga."""
    tropical = calculate_extended_limbs(
        provider, local_date=local_date, latitude_deg=latitude_deg,
        longitude_deg=longitude_deg, timezone_name=timezone_name, at_utc=at_utc,
    )
    sidereal = calculate_sidereal_limbs(provider, at_utc, ayanamsha_at)
    return CompleteLimbCalculation(tropical=tropical, sidereal=sidereal)
