"""Resolve the active sunrise-based Panchang day using an injected provider.

This module deliberately does not choose or approve a sunrise convention. It
only consumes the event definition supplied by an already configured provider.
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.astronomy.models import SunriseDayEvents
from app.astronomy.provider import AstronomyProvider


class SunriseDayResolutionError(RuntimeError):
    """Base class for fail-closed sunrise-day resolution failures."""


class SunriseIntervalNotFoundError(SunriseDayResolutionError):
    """No candidate sunrise interval contains the requested instant."""


class SunriseIntervalAmbiguousError(SunriseDayResolutionError):
    """More than one candidate sunrise interval contains the instant."""


class InvalidSunriseDayEventsError(SunriseDayResolutionError):
    """Provider events violate the resolver's date-window contract."""


@dataclass(frozen=True, slots=True)
class SunriseDayResolution:
    """Resolved sunrise-day label and the exact UTC interval that contains at."""

    panchang_date: date
    sunrise_utc: datetime
    sunset_utc: datetime
    next_sunrise_utc: datetime
    timezone_name: str

    def __post_init__(self) -> None:
        if not self.sunrise_utc < self.sunset_utc < self.next_sunrise_utc:
            raise ValueError("resolved events must satisfy sunrise < sunset < next sunrise")
        for field_name in ("sunrise_utc", "sunset_utc", "next_sunrise_utc"):
            value = getattr(self, field_name)
            if value.tzinfo is None or value.utcoffset() != timedelta(0):
                raise ValueError(f"{field_name} must be a timezone-aware UTC datetime")


def _validate_inputs(
    instant_utc: datetime,
    latitude_deg: float,
    longitude_deg: float,
    timezone_name: str,
) -> ZoneInfo:
    if not isinstance(instant_utc, datetime) or instant_utc.tzinfo is None:
        raise ValueError("instant_utc must be a timezone-aware UTC datetime")
    if instant_utc.utcoffset() != timedelta(0):
        raise ValueError("instant_utc must have a zero UTC offset")

    for value, field_name, minimum, maximum in (
        (latitude_deg, "latitude_deg", -90.0, 90.0),
        (longitude_deg, "longitude_deg", -180.0, 180.0),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field_name} must be a finite number in [{minimum}, {maximum}]")
        if not math.isfinite(value) or not minimum <= value <= maximum:
            raise ValueError(f"{field_name} must be a finite number in [{minimum}, {maximum}]")

    if not isinstance(timezone_name, str) or not timezone_name:
        raise ValueError("timezone_name must be a valid IANA timezone identifier")
    try:
        return ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError("timezone_name must be a valid IANA timezone identifier") from exc


def _local_midnight_utc(day: date, zone: ZoneInfo) -> datetime:
    """Construct this date's local midnight independently, then convert to UTC."""
    return datetime.combine(day, time.min, tzinfo=zone).astimezone(timezone.utc)


def _validate_event_window(
    events: SunriseDayEvents,
    local_date: date,
    zone: ZoneInfo,
) -> None:
    if not isinstance(events, SunriseDayEvents):
        raise InvalidSunriseDayEventsError("provider must return SunriseDayEvents")

    start_utc = _local_midnight_utc(local_date, zone)
    next_start_utc = _local_midnight_utc(local_date + timedelta(days=1), zone)
    following_start_utc = _local_midnight_utc(local_date + timedelta(days=2), zone)

    if not start_utc <= events.sunrise_utc < next_start_utc:
        raise InvalidSunriseDayEventsError(
            f"sunrise does not belong to requested local date {local_date.isoformat()}"
        )
    if not start_utc <= events.sunset_utc < next_start_utc:
        raise InvalidSunriseDayEventsError(
            f"sunset does not belong to requested local date {local_date.isoformat()}"
        )
    if not next_start_utc <= events.next_sunrise_utc < following_start_utc:
        raise InvalidSunriseDayEventsError(
            f"next sunrise does not belong to local date {(local_date + timedelta(days=1)).isoformat()}"
        )


def resolve_panchang_day(
    *,
    instant_utc: datetime,
    latitude_deg: float,
    longitude_deg: float,
    timezone_name: str,
    astronomy_provider: AstronomyProvider,
) -> SunriseDayResolution:
    """Resolve exactly one [sunrise, next sunrise) interval containing instant.

    The provider is queried for the preceding local date and the current local
    date. No 24-hour arithmetic is used for local-day boundaries. Provider
    exceptions are intentionally allowed to propagate without being relabelled.
    """
    zone = _validate_inputs(instant_utc, latitude_deg, longitude_deg, timezone_name)
    if astronomy_provider is None or not callable(getattr(astronomy_provider, "sunrise_day", None)):
        raise ValueError("astronomy_provider must implement sunrise_day")

    local_date = instant_utc.astimezone(zone).date()
    previous_date = local_date - timedelta(days=1)

    previous_events = astronomy_provider.sunrise_day(
        previous_date, latitude_deg, longitude_deg, timezone_name
    )
    current_events = astronomy_provider.sunrise_day(
        local_date, latitude_deg, longitude_deg, timezone_name
    )

    _validate_event_window(previous_events, previous_date, zone)
    _validate_event_window(current_events, local_date, zone)

    if previous_events.next_sunrise_utc != current_events.sunrise_utc:
        raise InvalidSunriseDayEventsError(
            "adjacent provider intervals must share the same boundary sunrise"
        )

    instant = instant_utc.astimezone(timezone.utc)
    candidates = (
        (previous_date, previous_events),
        (local_date, current_events),
    )
    matches = [
        (day, events)
        for day, events in candidates
        if events.sunrise_utc <= instant < events.next_sunrise_utc
    ]

    if not matches:
        raise SunriseIntervalNotFoundError(
            "no candidate sunrise interval contains the requested instant"
        )
    if len(matches) != 1:
        raise SunriseIntervalAmbiguousError(
            "multiple candidate sunrise intervals contain the requested instant"
        )

    selected_date, selected = matches[0]
    return SunriseDayResolution(
        panchang_date=selected_date,
        sunrise_utc=selected.sunrise_utc,
        sunset_utc=selected.sunset_utc,
        next_sunrise_utc=selected.next_sunrise_utc,
        timezone_name=timezone_name,
    )
