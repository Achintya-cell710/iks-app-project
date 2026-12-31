"""Traditional Rahu Kaal interval from local sunrise and sunset.

The daytime interval is divided into eight equal parts. The weekday selects
one part; no fixed clock-time table or night-time extrapolation is used.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Python weekday(): Monday=0 ... Sunday=6. Segment numbers are 1-based.
_RAHU_SEGMENT_BY_WEEKDAY = (2, 7, 5, 6, 4, 3, 8)


@dataclass(frozen=True, slots=True)
class RahuKaalInterval:
    local_date: date
    timezone: str
    segment: int
    sunrise_utc: datetime
    sunset_utc: datetime
    starts_at: datetime
    ends_at: datetime
    duration_seconds: float


def calculate_rahu_kaal(
    local_date: date,
    sunrise_utc: datetime,
    sunset_utc: datetime,
    timezone_name: str,
) -> RahuKaalInterval:
    """Calculate Rahu Kaal as a weekday-selected eighth of daytime."""
    for value, name in ((sunrise_utc, "sunrise_utc"), (sunset_utc, "sunset_utc")):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{name} must be timezone-aware")
        if value.utcoffset() != timedelta(0):
            raise ValueError(f"{name} must be expressed in UTC")
    if not sunrise_utc < sunset_utc:
        raise ValueError("sunrise_utc must be earlier than sunset_utc")
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("timezone_name must be a valid IANA timezone") from exc

    duration = (sunset_utc - sunrise_utc).total_seconds()
    if duration <= 0:
        raise ValueError("Daylight duration must be positive")
    segment = _RAHU_SEGMENT_BY_WEEKDAY[local_date.weekday()]
    starts_at = sunrise_utc + timedelta(seconds=duration * (segment - 1) / 8)
    ends_at = sunrise_utc + timedelta(seconds=duration * segment / 8)
    if starts_at.astimezone(zone).date() != local_date:
        raise ValueError("Solar events do not belong to the requested local date")
    return RahuKaalInterval(
        local_date=local_date,
        timezone=timezone_name,
        segment=segment,
        sunrise_utc=sunrise_utc,
        sunset_utc=sunset_utc,
        starts_at=starts_at,
        ends_at=ends_at,
        duration_seconds=(ends_at - starts_at).total_seconds(),
    )


def serialize_rahu_kaal(interval: RahuKaalInterval) -> dict[str, object]:
    """Serialize the interval in the location's local civil time."""
    zone = ZoneInfo(interval.timezone)
    return {
        "local_date": interval.local_date.isoformat(),
        "timezone": interval.timezone,
        "segment": interval.segment,
        "starts_at": interval.starts_at.astimezone(zone).isoformat(),
        "ends_at": interval.ends_at.astimezone(zone).isoformat(),
        "duration_minutes": round(interval.duration_seconds / 60, 2),
        "status": "preview_only_unapproved",
    }
