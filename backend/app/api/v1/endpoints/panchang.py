"""Panchang v1 endpoints.

The current endpoint exposes only values whose calculation convention is
currently supported. Sidereal limbs and traditional Karana naming remain
unavailable until their conventions are separately approved.
"""
from datetime import date, datetime, timezone
import math
import re
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Query, Request

from app.astronomy.provider import AstronomyProvider
from app.astronomy.errors import AstronomyProviderError
from app.astronomy.sunrise_day_resolver import SunriseDayResolutionError
from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider
from app.astronomy.sunrise_day_resolver import resolve_panchang_day
from app.calculations.tithi import tithi_index
from app.calculations.sidereal import nakshatra_index, yoga_index
from app.core.errors import APIError
from app.schemas.panchang import (
    ConventionListResponse, ConventionData, CurrentValues, LimbValue,
    LocationData, PanchangResponse, SolarEvents, UdayaValues, VaraValue,
    WarningItem,
)

router = APIRouter()
VARA_NAMES = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")


def list_conventions() -> ConventionListResponse:
    return ConventionListResponse(
        profiles=[], default_profile_id=None,
        note="No complete Panchang convention profile has been registered or approved.",
    )


@router.get("/conventions", response_model=ConventionListResponse, summary="List Panchang convention profiles")
def conventions() -> ConventionListResponse:
    return list_conventions()


def get_astronomy_provider(request: Request) -> AstronomyProvider:
    """Load only a locally provisioned kernel; never download ephemeris data."""
    cached = getattr(request.app.state, "astronomy_provider", None)
    if cached is not None:
        return cached
    path = request.app.state.settings.ephemeris_path
    if not path:
        raise APIError(503, "ASTRONOMY_PROVIDER_UNAVAILABLE",
                       "No local ephemeris kernel is configured.")
    try:
        provider = SkyfieldAstronomyProvider.from_file(Path(path))
    except Exception as exc:
        # Keep implementation details out of the public API error envelope.
        raise APIError(503, "ASTRONOMY_PROVIDER_UNAVAILABLE",
                       "The configured local ephemeris provider could not be loaded.") from exc
    request.app.state.astronomy_provider = provider
    return provider


def _parse_instant(at: str, timezone_name: str) -> tuple[datetime, ZoneInfo]:
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise APIError(400, "INVALID_TIME_ZONE", "The supplied timezone is not a valid IANA timezone.") from exc
    # Accept the RFC3339 profile used by the API: full date/time, seconds,
    # optional fractional seconds, and an explicit Z or ±HH:MM offset.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", at):
        raise APIError(400, "INVALID_TIMESTAMP",
                       "at must be an RFC3339 timestamp with seconds and an explicit UTC offset.")
    try:
        instant = datetime.fromisoformat(at[:-1] + "+00:00" if at.endswith("Z") else at)
    except ValueError as exc:
        raise APIError(400, "INVALID_TIMESTAMP", "at must be a valid RFC3339 timestamp.") from exc
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise APIError(400, "INVALID_TIMESTAMP", "at must include an explicit UTC offset.")
    if instant.utcoffset() != instant.astimezone(zone).utcoffset():
        raise APIError(400, "TIMESTAMP_OFFSET_MISMATCH",
                       "The timestamp UTC offset does not match the supplied IANA timezone at that instant.",
                       {"timezone": timezone_name, "at": at})
    return instant.astimezone(timezone.utc), zone


def _tithi(longitudes, at: datetime) -> LimbValue:
    index = tithi_index(longitudes.sun_longitude_deg, longitudes.moon_longitude_deg)
    return LimbValue(index=index, name=f"Tithi {index}",
                     paksha="Shukla" if index <= 15 else "Krishna",
                     starts_at=None, ends_at=None, is_active=True)


@router.get("/current", response_model=PanchangResponse, responses={
    400: {"description": "Invalid request or timestamp offset"},
    404: {"description": "Unknown convention profile"},
    422: {"description": "Calculation outside supported range"},
    503: {"description": "Local ephemeris or solar events unavailable"},
}, summary="Resolve the current sunrise-based Panchang day")
def get_current_panchang(
    request: Request,
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    timezone_name: str = Query(..., alias="timezone", min_length=1, max_length=64),
    at: str = Query(..., description="ISO-8601 instant with explicit UTC offset."),
    profile_id: str | None = Query(default=None),
) -> PanchangResponse:
    """Return sunrise-day assignment and tropical-longitude Tithi values."""
    if not math.isfinite(latitude) or not math.isfinite(longitude):
        raise APIError(400, "INVALID_COORDINATES", "Latitude and longitude must be finite.")
    if profile_id:
        raise APIError(404, "UNKNOWN_PROFILE", "The requested convention profile does not exist.",
                       {"profile_id": profile_id})
    instant_utc, zone = _parse_instant(at, timezone_name)
    provider = get_astronomy_provider(request)
    try:
        resolved = resolve_panchang_day(
            instant_utc=instant_utc, latitude_deg=latitude,
            longitude_deg=longitude, timezone_name=timezone_name,
            astronomy_provider=provider,
        )
        current_positions = provider.apparent_geocentric_ecliptic_longitudes(instant_utc)
        sunrise_positions = provider.apparent_geocentric_ecliptic_longitudes(resolved.sunrise_utc)
    except APIError:
        raise
    except Exception as exc:
        # Fail closed for provider and calculation failures; never leak internals.
        raise APIError(503, "ASTRONOMY_CALCULATION_UNAVAILABLE",
                       "Required sunrise or ephemeris data is unavailable for this request.") from exc

    vara_index = (resolved.panchang_date.weekday() + 1) % 7
    vara = VaraValue(index=vara_index, name=VARA_NAMES[vara_index])
    current = CurrentValues(as_of=instant_utc, tithi=_tithi(current_positions, instant_utc),
                            vara=vara,
                            nakshatra=nakshatra_index(current_positions.moon_longitude_deg, instant_utc),
                            yoga=yoga_index(current_positions.sun_longitude_deg, current_positions.moon_longitude_deg, instant_utc),
                            karana=None)
    udaya = UdayaValues(at=resolved.sunrise_utc,
                        tithi=_tithi(sunrise_positions, resolved.sunrise_utc),
                        vara=vara,
                        nakshatra=nakshatra_index(sunrise_positions.moon_longitude_deg, resolved.sunrise_utc),
                        yoga=yoga_index(sunrise_positions.sun_longitude_deg, sunrise_positions.moon_longitude_deg, resolved.sunrise_utc),
                        karana=None)
    return PanchangResponse(
        date=resolved.panchang_date, timezone=timezone_name,
        location=LocationData(latitude=latitude, longitude=longitude),
        convention=ConventionData(
            profile_id="local-v1-lahiri", status="draft",
            ephemeris="de440s", ayanamsha="Lahiri (Chitrapaksha)",
            daily_assignment="local apparent upper-limb sunrise; [sunrise, next_sunrise)",
            month_system=None,
        ),
        solar_events=SolarEvents(sunrise=resolved.sunrise_utc,
                                 sunset=resolved.sunset_utc,
                                 next_sunrise=resolved.next_sunrise_utc,
                                 source="Skyfield DE440s; local v1 sunrise convention"),
        current=current, udaya=udaya, transitions=[],
        warnings=[
            WarningItem(code="SIDEREAL_LAHIRI_V1",
                        message="Nakshatra and Yoga use the approved Lahiri (Chitrapaksha) sidereal convention; independent reference validation remains in progress."),
            WarningItem(code="KARANA_NAMING_PENDING",
                        message="Karana is unavailable until the traditional naming sequence is verified and approved."),
            WarningItem(code="PARTIAL_CONVENTION",
                        message="Lahiri sidereal Nakshatra and Yoga are enabled; Karana naming and the complete Panchang profile remain pending validation."),
        ],
    )


@router.get("", response_model=PanchangResponse, responses={
    400: {"description": "Invalid request or timestamp offset"},
    404: {"description": "Unknown convention profile"},
    409: {"description": "No complete approved convention profile"},
    422: {"description": "Calculation outside supported range"},
    503: {"description": "Sunrise or astronomy provider unavailable"},
}, summary="Get Panchang for an explicit sunrise-based Panchang day")
def get_panchang(
    date_value: str = Query(..., alias="date", description="Local Gregorian date on which the day's sunrise occurs (YYYY-MM-DD)."),
    latitude: float = Query(...),
    longitude: float = Query(...),
    timezone_name: str = Query(..., alias="timezone", min_length=1, max_length=64),
    at: str = Query(..., description="Required ISO-8601 instant with explicit UTC offset."),
    profile_id: str | None = Query(default=None),
) -> None:
    try:
        requested_date = date.fromisoformat(date_value)
        if requested_date.isoformat() != date_value:
            raise ValueError("non-canonical date")
    except ValueError as exc:
        raise APIError(400, "INVALID_DATE", "date must use YYYY-MM-DD format.") from exc
    if not math.isfinite(latitude) or not math.isfinite(longitude) or not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise APIError(400, "INVALID_COORDINATES", "Latitude or longitude is outside the valid finite range.")
    instant, _ = _parse_instant(at, timezone_name)
    if profile_id:
        raise APIError(404, "UNKNOWN_PROFILE", "The requested convention profile does not exist.", {"profile_id": profile_id})
    raise APIError(409, "CONVENTION_NOT_APPROVED",
                   "The explicit-date endpoint remains unavailable until a complete Panchang convention profile is approved.",
                   {"panchang_date": requested_date.isoformat(), "as_of": instant.isoformat()})
