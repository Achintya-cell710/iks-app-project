"""Panchang v1 contract endpoints; calculations remain fail-closed until approved."""
from datetime import date as Date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from app.api.v1.errors import error_response
from app.schemas.panchang import ConventionsResponse, PanchangResponse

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
