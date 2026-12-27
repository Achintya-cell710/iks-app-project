"""Stable response assembly for a fully calculated Panchang day.

This adapter only serializes already-computed values. It does not choose
astronomical conventions, calculate observances, or enable the API.
"""
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any

from app.calculations.complete_limb_service import CompleteLimbCalculation
from app.calculations.vara import VaraAssignment

def _iso(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("All response instants must be timezone-aware")
    return value.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def assemble_calculation_metadata(
    result: CompleteLimbCalculation,
    vara: VaraAssignment,
    *,
    local_date: date,
    timezone_name: str,
    latitude_deg: float,
    longitude_deg: float,
    convention_profile_id: str,
    ayanamsha_name: str,
) -> dict[str, Any]:
    """Serialize calculation outputs into a versioned internal response object."""
    if vara.local_date != local_date:
        raise ValueError("Vara date must match the requested local Panchang date")
    if not convention_profile_id.strip() or not ayanamsha_name.strip():
        raise ValueError("An explicit convention profile and ayanamsha name are required")
    tropical=result.tropical
    sidereal=result.sidereal
    transitions=[
        {"limb":"tithi","from_index":tropical.next_tithi_boundary.from_index,
         "to_index":tropical.next_tithi_boundary.to_index,"at":_iso(tropical.next_tithi_boundary.instant_utc)},
        {"limb":"karana","from_index":tropical.next_karana_boundary.from_index,
         "to_index":tropical.next_karana_boundary.to_index,"at":_iso(tropical.next_karana_boundary.instant_utc)},
        {"limb":"nakshatra","from_index":sidereal.next_nakshatra_boundary.from_index,
         "to_index":sidereal.next_nakshatra_boundary.to_index,"at":_iso(sidereal.next_nakshatra_boundary.instant_utc)},
        {"limb":"yoga","from_index":sidereal.next_yoga_boundary.from_index,
         "to_index":sidereal.next_yoga_boundary.to_index,"at":_iso(sidereal.next_yoga_boundary.instant_utc)},
    ]
    return {
        "contract_version":"v1",
        "date":local_date.isoformat(),
        "timezone":timezone_name,
        "location":{"latitude":latitude_deg,"longitude":longitude_deg},
        "convention":{"profile_id":convention_profile_id,"ayanamsha":ayanamsha_name,
                      "status":"unapproved_pending_independent_validation"},
        "solar_events":{"sunrise":_iso(tropical.sunrise_utc),
                        "sunset":_iso(tropical.sunset_utc),
                        "next_sunrise":_iso(tropical.next_sunrise_utc)},
        "current":{"tithi_index":tropical.current_tithi_index,
                   "karana_index":tropical.current_karana_index,
                   "karana_name":tropical.current_karana_name,
                   "nakshatra_index":sidereal.nakshatra_index,
                   "yoga_index":sidereal.yoga_index,
                   "vara_index":vara.index,"vara_name":vara.name},
        "udaya":{"tithi_index":tropical.udaya_tithi_index},
        "transitions":transitions,
        "warnings":[{"code":"NOT_PRODUCTION_APPROVED",
                     "message":"Calculation metadata only; convention and ephemeris validation are incomplete."}],
    }
