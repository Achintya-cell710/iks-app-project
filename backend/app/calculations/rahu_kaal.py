"""Pure daytime Rahu Kaal calculation from local sunrise and sunset."""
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
    """Calculate the weekday-selected one-eighth of the local daytime."""
    for value, name in ((sunrise_utc, "sunrise_utc"), (sunset_utc, "sunset_utc")):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{name} must be a timezone-aware datetime")
        if value.utcoffset() != timedelta(0):
            raise ValueError(f"{name} must be expressed in UTC")
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("timezone_name must be a valid IANA timezone") from exc

    if not sunrise_utc < sunset_utc:
        raise ValueError("sunrise_utc must be earlier than sunset_utc")
    if sunrise_utc.astimezone(zone).date() != local_date:
        raise ValueError("sunrise must belong to the requested local date")
    if sunset_utc.astimezone(zone).date() != local_date:
        raise ValueError("sunset must belong to the requested local date")

    daylight_seconds = (sunset_utc - sunrise_utc).total_seconds()
    if daylight_seconds <= 0:
        raise ValueError("Daylight duration must be positive")
    segment = _RAHU_SEGMENT_BY_WEEKDAY[local_date.weekday()]
    segment_seconds = daylight_seconds / 8
    starts_at = sunrise_utc + timedelta(seconds=segment_seconds * (segment - 1))
    ends_at = sunrise_utc + timedelta(seconds=segment_seconds * segment)
    return RahuKaalInterval(
        local_date=local_date,
        timezone=timezone_name,
        segment=segment,
        sunrise_utc=sunrise_utc,
        sunset_utc=sunset_utc,
        starts_at=starts_at,
        ends_at=ends_at,
        duration_seconds=segment_seconds,
    )


def serialize_rahu_kaal(interval: RahuKaalInterval) -> dict[str, object]:
    """Serialize exact instants in the requested local timezone."""
    zone = ZoneInfo(interval.timezone)
    return {
        "local_date": interval.local_date.isoformat(),
        "timezone": interval.timezone,
        "segment": interval.segment,
        "sunrise": interval.sunrise_utc.astimezone(zone).isoformat(),
        "sunset": interval.sunset_utc.astimezone(zone).isoformat(),
        "starts_at": interval.starts_at.astimezone(zone).isoformat(),
        "ends_at": interval.ends_at.astimezone(zone).isoformat(),
        "duration_seconds": interval.duration_seconds,
        "status": "preview_only_unapproved",
    }
