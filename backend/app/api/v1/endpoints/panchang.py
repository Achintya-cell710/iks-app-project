"""Panchang v1 contract endpoints; calculations remain fail-closed until approved."""
from datetime import date as Date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from app.api.v1.errors import error_response
from app.schemas.panchang import ConventionsResponse, PanchangResponse, PanchangPreviewResponse

router = APIRouter()

class PanchangQuery(BaseModel):
    date: Date
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str
    at: datetime
    profile_id: str | None = None
    model_config = ConfigDict(extra="forbid")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("A valid IANA timezone is required.")
        return value

    @field_validator("at")
    @classmethod
    def require_explicit_offset(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timestamp must include an explicit numeric UTC offset.")
        return value

@router.get("/panchang/conventions", response_model=ConventionsResponse, summary="List Panchang convention profiles")
def list_conventions() -> ConventionsResponse:
    # No profile is approved yet. Never infer or silently choose one.
    return ConventionsResponse(profiles=[])

@router.get("/panchang", response_model=PanchangResponse, responses={
    400: {"description": "Invalid request", "content": {"application/json": {"example": {"error": {"code": "INVALID_DATE", "message": "Request validation failed.", "details": {}}}}}},
    404: {"description": "Unknown convention profile"},
    409: {"description": "No approved convention profile"},
    503: {"description": "Astronomy provider or sunrise unavailable"},
})
def get_panchang(
    date: Date = Query(...),
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    timezone: str = Query(...),
    at: datetime = Query(...),
    profile_id: str | None = Query(default=None),
):
    try:
        query = PanchangQuery(date=date, latitude=latitude, longitude=longitude,
                              timezone=timezone, at=at, profile_id=profile_id)
    except ValidationError as exc:
        issues = [{"field": ".".join(str(p) for p in item.get("loc", [])),
                   "message": item.get("msg", "Invalid value")} for item in exc.errors()]
        first = issues[0] if issues else {"field": "request", "message": "Invalid request"}
        code = "INVALID_TIME_ZONE" if first["field"] == "timezone" else "INVALID_TIMESTAMP"
        return error_response(400, code, "Request validation failed.", {"fields": issues})
    zone = ZoneInfo(query.timezone)
    local_offset = query.at.astimezone(zone).utcoffset()
    supplied_offset = query.at.utcoffset()
    if local_offset != supplied_offset:
        return error_response(400, "TIMESTAMP_OFFSET_MISMATCH",
            "The timestamp offset does not match the supplied IANA timezone at that instant.",
            {"timezone": query.timezone, "supplied_offset_seconds": int(supplied_offset.total_seconds()),
             "expected_offset_seconds": int(local_offset.total_seconds())})

    if query.profile_id:
        return error_response(404, "UNKNOWN_PROFILE",
            "The requested convention profile is not registered.",
            {"profile_id": query.profile_id})
    return error_response(409, "CONVENTION_NOT_APPROVED",
        "No Panchang convention profile is approved for calculation. No values were generated.",
        {"available_profiles": []})


@router.get("/panchang/engine-status", summary="Report astronomy engine readiness")
def astronomy_engine_status():
    """Expose safe readiness diagnostics; never expose local paths or checksums."""
    from app.astronomy.factory import astronomy_provider_status
    status = astronomy_provider_status()
    return {
        "provider_enabled": status.enabled,
        "provider_available": status.available,
        "provider": status.provider,
        "ephemeris": status.ephemeris,
        "reason": status.reason,
        "calculations_activated": False,
        "activation_note": "Panchang calculations remain gated until a convention profile is approved.",
    }


@router.get("/panchang/preview", response_model=PanchangPreviewResponse, summary="Preview Panchang calculations (non-production)")
def preview_panchang(
    date: Date = Query(...),
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    timezone: str = Query(...),
    at: datetime = Query(...),
    ayanamsha_deg: float = Query(..., ge=-360, le=360),
):
    """Run explicitly labelled preview calculations; never represents approval."""
    from math import isfinite
    from app.astronomy.factory import get_astronomy_provider
    from app.core.config import get_settings
    from app.calculations.complete_limb_service import calculate_complete_limbs
    from app.calculations.sunrise_tithi import SunriseDayIntervalError
    from app.calculations.response_assembler import assemble_calculation_metadata
    from app.calculations.vara import vara_at_sunrise
    from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal
    settings = get_settings()
    if not settings.panchang_preview_enabled:
        return error_response(404, "PREVIEW_DISABLED", "Panchang preview is disabled.")
    if at.tzinfo is None or at.utcoffset() is None:
        return error_response(400, "INVALID_TIMESTAMP", "Timestamp must include a UTC offset.")
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        return error_response(400, "INVALID_TIME_ZONE", "A valid IANA timezone is required.")
    if at.astimezone(zone).utcoffset() != at.utcoffset():
        return error_response(400, "TIMESTAMP_OFFSET_MISMATCH", "Timestamp offset does not match the IANA timezone.")
    if not isfinite(ayanamsha_deg):
        return error_response(400, "INVALID_AYANAMSHA", "A finite explicit preview offset is required.")
    provider = get_astronomy_provider()
    if provider is None:
        return error_response(503, "ASTRONOMY_PROVIDER_UNAVAILABLE", "Verified ephemeris provider is not configured.")
    try:
        result = calculate_complete_limbs(
            provider, local_date=date, latitude_deg=latitude, longitude_deg=longitude,
            timezone_name=timezone, at_utc=at,
            ayanamsha_at=lambda _instant: ayanamsha_deg,
        )
        vara = vara_at_sunrise(date, timezone)
        rahu_kaal = serialize_rahu_kaal(calculate_rahu_kaal(
            date, result.tropical.sunrise_utc, result.tropical.sunset_utc, timezone
        ))
        payload = assemble_calculation_metadata(
            result, vara, local_date=date, timezone_name=timezone,
            latitude_deg=latitude, longitude_deg=longitude,
            convention_profile_id="preview-only",
            ayanamsha_name=f"explicit-preview-offset-{ayanamsha_deg:g}-degrees",
        )
        payload["convention"]["status"] = "preview_only_unapproved"
        payload["rahu_kaal"] = rahu_kaal
        payload["warnings"] = [
            {"code": "PREVIEW_ONLY", "message": "Not an approved Panchang profile; do not use for religious observance or production display."},
            {"code": "EXPLICIT_AYANAMSHA_OFFSET", "message": "The supplied constant offset is for software integration testing only; it is not a validated ayanamsha model."},
        ]
        return payload
    except SunriseDayIntervalError as exc:
        return error_response(400, "TIMESTAMP_OUTSIDE_PANCHANG_DAY",
            "The requested timestamp must fall between sunrise on the requested date and the following sunrise.",
            {"sunrise_utc": exc.sunrise_utc.isoformat(), "next_sunrise_utc": exc.next_sunrise_utc.isoformat()})
    except (ValueError, OSError, RuntimeError) as exc:
        return error_response(503, "CALCULATION_UNAVAILABLE", "Preview calculation could not be completed.", {"reason": str(exc)})
