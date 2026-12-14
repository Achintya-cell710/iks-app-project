"""Panchang v1 endpoints. Calculation remains blocked until a profile is approved."""
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, Query
from app.core.errors import APIError
from app.schemas.panchang import ConventionListResponse, PanchangResponse

router = APIRouter()

@router.get("/conventions", response_model=ConventionListResponse, summary="List Panchang convention profiles")
def list_conventions() -> ConventionListResponse:
    return ConventionListResponse(profiles=[], default_profile_id=None,
        note="No Panchang convention profile has been registered or approved yet.")

@router.get("", response_model=PanchangResponse, responses={
    400: {"description": "Invalid request or timestamp offset"},
    404: {"description": "Unknown convention profile"},
    409: {"description": "No approved convention profile"},
    422: {"description": "Calculation outside supported range"},
    503: {"description": "Sunrise or astronomy provider unavailable"},
}, summary="Get Panchang for a sunrise-based Panchang day")
def get_panchang(
    date: str = Query(..., description="Panchang-day label: local Gregorian date on which the day's sunrise occurs (YYYY-MM-DD)."),
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    timezone: str = Query(..., min_length=1, max_length=64, description="IANA timezone identifier."),
    at: str = Query(..., description="Required ISO-8601 instant with explicit UTC offset, within the selected sunrise-to-next-sunrise interval."),
    profile_id: str | None = Query(default=None),
) -> None:
    """Validate the v1 request and fail closed until an approved profile exists."""
    try:
        requested_date = datetime.strptime(date, "%Y-%m-%d").date()
        if requested_date.isoformat() != date:
            raise ValueError("date must use zero-padded YYYY-MM-DD format")
    except ValueError as exc:
        raise APIError(400, "INVALID_DATE", "date must use YYYY-MM-DD format.") from exc
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise APIError(400, "INVALID_TIME_ZONE", "The supplied timezone is not a valid IANA timezone.") from exc
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise APIError(400, "INVALID_COORDINATES", "Latitude or longitude is outside the valid range.")
    try:
        requested_instant = datetime.fromisoformat(at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise APIError(400, "INVALID_TIMESTAMP", "at must be a valid ISO-8601 timestamp.") from exc
    if requested_instant.tzinfo is None or requested_instant.utcoffset() is None:
        raise APIError(400, "INVALID_TIMESTAMP", "at must include an explicit UTC offset.")
    if requested_instant.utcoffset() != requested_instant.astimezone(zone).utcoffset():
        raise APIError(400, "TIMESTAMP_OFFSET_MISMATCH",
            "The timestamp UTC offset does not match the supplied IANA timezone at that instant.",
            {"timezone": timezone, "at": at})
    if profile_id:
        raise APIError(404, "UNKNOWN_PROFILE", "The requested convention profile does not exist.", {"profile_id": profile_id})
    # Sunrise boundaries cannot be resolved until an approved source/profile exists.
    # Fail closed; do not guess the sunrise interval or return fabricated values.
    raise APIError(409, "CONVENTION_NOT_APPROVED",
        "Panchang calculation is unavailable because no convention profile has been approved.",
        {"panchang_date": requested_date.isoformat(), "timezone": timezone,
         "as_of": requested_instant.isoformat(),
         "sunrise_interval_validation": "pending_approved_sunrise_provider"})
