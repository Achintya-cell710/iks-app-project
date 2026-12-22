"""Controlled-provider tests for sunrise-day resolution."""
from datetime import date, datetime, timedelta, timezone
import math

import pytest

from app.astronomy.errors import SolarEventUnavailableError
from app.astronomy.models import SunriseDayEvents
from app.astronomy.sunrise_day_resolver import (
    InvalidSunriseDayEventsError,
    resolve_panchang_day,
)

UTC = timezone.utc
PUNE_LAT = 18.5204
PUNE_LON = 73.8567


class ControlledProvider:
    def __init__(self, events_by_date):
        self.events_by_date = events_by_date
        self.calls = []

    def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
        self.calls.append((local_date, latitude_deg, longitude_deg, timezone_name))
        result = self.events_by_date[local_date]
        if isinstance(result, Exception):
            raise result
        return result


def pune_provider():
    return ControlledProvider({
        date(2026, 12, 18): SunriseDayEvents(
            datetime(2026, 12, 18, 1, 30, tzinfo=UTC),
            datetime(2026, 12, 18, 12, 30, tzinfo=UTC),
            datetime(2026, 12, 19, 1, 31, tzinfo=UTC),
        ),
        date(2026, 12, 19): SunriseDayEvents(
            datetime(2026, 12, 19, 1, 31, tzinfo=UTC),
            datetime(2026, 12, 19, 12, 31, tzinfo=UTC),
            datetime(2026, 12, 20, 1, 32, tzinfo=UTC),
        ),
        date(2026, 12, 20): SunriseDayEvents(
            datetime(2026, 12, 20, 1, 32, tzinfo=UTC),
            datetime(2026, 12, 20, 12, 32, tzinfo=UTC),
            datetime(2026, 12, 21, 1, 33, tzinfo=UTC),
        ),
    })


def resolve(provider, instant):
    return resolve_panchang_day(
        instant_utc=instant,
        latitude_deg=PUNE_LAT,
        longitude_deg=PUNE_LON,
        timezone_name="Asia/Kolkata",
        astronomy_provider=provider,
    )


def test_before_sunrise_resolves_previous_local_date():
    provider = pune_provider()
    result = resolve(provider, datetime(2026, 12, 19, 0, 0, tzinfo=UTC))
    assert result.panchang_date == date(2026, 12, 18)
    assert result.sunrise_utc == datetime(2026, 12, 18, 1, 30, tzinfo=UTC)
    assert [call[0] for call in provider.calls] == [date(2026, 12, 18), date(2026, 12, 19)]


def test_at_sunrise_is_included_in_new_day():
    provider = pune_provider()
    result = resolve(provider, datetime(2026, 12, 19, 1, 31, tzinfo=UTC))
    assert result.panchang_date == date(2026, 12, 19)


def test_at_next_sunrise_rolls_to_following_label():
    provider = pune_provider()
    result = resolve(provider, datetime(2026, 12, 20, 1, 32, tzinfo=UTC))
    assert result.panchang_date == date(2026, 12, 19)


def test_after_sunset_retains_current_sunrise_day():
    provider = pune_provider()
    result = resolve(provider, datetime(2026, 12, 19, 15, 0, tzinfo=UTC))
    assert result.panchang_date == date(2026, 12, 19)


def test_provider_receives_preceding_then_current_local_date():
    provider = pune_provider()
    resolve(provider, datetime(2026, 12, 19, 4, 0, tzinfo=UTC))
    assert provider.calls == [
        (date(2026, 12, 18), PUNE_LAT, PUNE_LON, "Asia/Kolkata"),
        (date(2026, 12, 19), PUNE_LAT, PUNE_LON, "Asia/Kolkata"),
    ]



def test_dst_fall_back_uses_25_hour_local_day_without_24_hour_arithmetic():
    provider = ControlledProvider({
        date(2026, 10, 31): SunriseDayEvents(
            datetime(2026, 10, 31, 11, 15, tzinfo=UTC),
            datetime(2026, 10, 31, 22, 0, tzinfo=UTC),
            datetime(2026, 11, 1, 11, 16, tzinfo=UTC),
        ),
        date(2026, 11, 1): SunriseDayEvents(
            datetime(2026, 11, 1, 11, 16, tzinfo=UTC),
            datetime(2026, 11, 1, 22, 30, tzinfo=UTC),
            datetime(2026, 11, 2, 12, 17, tzinfo=UTC),
        ),
    })
    result = resolve_panchang_day(
        instant_utc=datetime(2026, 11, 1, 16, 0, tzinfo=UTC),
        latitude_deg=40.7128,
        longitude_deg=-74.006,
        timezone_name="America/New_York",
        astronomy_provider=provider,
    )
    assert result.panchang_date == date(2026, 11, 1)

def test_utc_local_date_rollover_uses_local_civil_date():
    provider = ControlledProvider({
        date(2026, 12, 18): SunriseDayEvents(
            datetime(2026, 12, 17, 20, 0, tzinfo=UTC),
            datetime(2026, 12, 18, 7, 0, tzinfo=UTC),
            datetime(2026, 12, 18, 20, 1, tzinfo=UTC),
        ),
        date(2026, 12, 19): SunriseDayEvents(
            datetime(2026, 12, 18, 20, 1, tzinfo=UTC),
            datetime(2026, 12, 19, 7, 1, tzinfo=UTC),
            datetime(2026, 12, 19, 20, 2, tzinfo=UTC),
        ),
    })
    result = resolve_panchang_day(
        instant_utc=datetime(2026, 12, 18, 20, 0, tzinfo=UTC),
        latitude_deg=18.5,
        longitude_deg=73.8,
        timezone_name="Asia/Kolkata",
        astronomy_provider=provider,
    )
    assert result.panchang_date == date(2026, 12, 18)


def test_dst_spring_forward_uses_independent_local_midnights():
    provider = ControlledProvider({
        date(2026, 3, 7): SunriseDayEvents(
            datetime(2026, 3, 7, 11, 0, tzinfo=UTC),
            datetime(2026, 3, 7, 22, 0, tzinfo=UTC),
            datetime(2026, 3, 8, 11, 0, tzinfo=UTC),
        ),
        date(2026, 3, 8): SunriseDayEvents(
            datetime(2026, 3, 8, 11, 0, tzinfo=UTC),
            datetime(2026, 3, 8, 23, 0, tzinfo=UTC),
            datetime(2026, 3, 9, 10, 59, tzinfo=UTC),
        ),
    })
    result = resolve_panchang_day(
        instant_utc=datetime(2026, 3, 8, 15, 0, tzinfo=UTC),
        latitude_deg=40.7128,
        longitude_deg=-74.006,
        timezone_name="America/New_York",
        astronomy_provider=provider,
    )
    assert result.panchang_date == date(2026, 3, 8)


@pytest.mark.parametrize("latitude,longitude", [
    (math.nan, 0.0), (math.inf, 0.0), (-math.inf, 0.0),
    (0.0, math.nan), (0.0, math.inf), (0.0, -math.inf),
    (91.0, 0.0), (-91.0, 0.0), (0.0, 181.0), (0.0, -181.0),
])
def test_rejects_non_finite_or_out_of_range_coordinates(latitude, longitude):
    provider = pune_provider()
    with pytest.raises(ValueError):
        resolve_panchang_day(
            instant_utc=datetime(2026, 12, 19, 4, 0, tzinfo=UTC),
            latitude_deg=latitude,
            longitude_deg=longitude,
            timezone_name="Asia/Kolkata",
            astronomy_provider=provider,
        )
    assert provider.calls == []


@pytest.mark.parametrize("instant", [
    datetime(2026, 12, 19, 4, 0),
    datetime(2026, 12, 19, 9, 30, tzinfo=timezone.utc).astimezone(
        timezone(timedelta(hours=5, minutes=30))
    ),
])
def test_rejects_naive_or_non_utc_instant(instant):
    with pytest.raises(ValueError):
        resolve(pune_provider(), instant)


def test_rejects_invalid_timezone_before_provider_call():
    provider = pune_provider()
    with pytest.raises(ValueError, match="IANA timezone"):
        resolve_panchang_day(
            instant_utc=datetime(2026, 12, 19, 4, 0, tzinfo=UTC),
            latitude_deg=PUNE_LAT,
            longitude_deg=PUNE_LON,
            timezone_name="Not/A_Zone",
            astronomy_provider=provider,
        )
    assert provider.calls == []


def test_fails_if_adjacent_intervals_have_a_gap_or_overlap():
    provider = pune_provider()
    provider.events_by_date[date(2026, 12, 19)] = SunriseDayEvents(
        datetime(2026, 12, 19, 1, 32, tzinfo=UTC),
        datetime(2026, 12, 19, 12, 31, tzinfo=UTC),
        datetime(2026, 12, 20, 1, 32, tzinfo=UTC),
    )
    with pytest.raises(InvalidSunriseDayEventsError, match="share the same boundary"):
        resolve(provider, datetime(2026, 12, 19, 4, 0, tzinfo=UTC))


def test_rejects_events_outside_their_requested_local_date_window():
    provider = pune_provider()
    provider.events_by_date[date(2026, 12, 18)] = SunriseDayEvents(
        datetime(2026, 12, 17, 1, 30, tzinfo=UTC),
        datetime(2026, 12, 17, 12, 30, tzinfo=UTC),
        datetime(2026, 12, 19, 1, 31, tzinfo=UTC),
    )
    with pytest.raises(InvalidSunriseDayEventsError, match="requested local date"):
        resolve(provider, datetime(2026, 12, 19, 4, 0, tzinfo=UTC))


def test_provider_solar_event_error_propagates_unchanged():
    provider = pune_provider()
    provider.events_by_date[date(2026, 12, 18)] = SolarEventUnavailableError("No sunrise")
    with pytest.raises(SolarEventUnavailableError, match="No sunrise"):
        resolve(provider, datetime(2026, 12, 19, 4, 0, tzinfo=UTC))


@pytest.mark.parametrize("bad_events", [
    object(),
])
def test_rejects_wrong_provider_result_type(bad_events):
    provider = pune_provider()
    provider.events_by_date[date(2026, 12, 18)] = bad_events
    with pytest.raises(InvalidSunriseDayEventsError, match="SunriseDayEvents"):
        resolve(provider, datetime(2026, 12, 19, 4, 0, tzinfo=UTC))
