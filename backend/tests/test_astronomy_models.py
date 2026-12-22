"""Validation tests for provider-neutral astronomy boundary models."""
from datetime import datetime, timedelta, timezone

import pytest

from app.astronomy.models import (
    GeocentricApparentEclipticLongitudes,
    SunriseDayEvents,
)


def test_longitude_model_accepts_valid_utc_positions() -> None:
    value = GeocentricApparentEclipticLongitudes(
        datetime(2026, 12, 18, tzinfo=timezone.utc), 359.9, 0.1
    )
    assert value.sun_longitude_deg == 359.9


@pytest.mark.parametrize("instant", [
    datetime(2026, 12, 18),
    datetime(2026, 12, 18, tzinfo=timezone(timedelta(hours=5, minutes=30))),
])
def test_longitude_model_rejects_naive_or_non_utc_datetime(instant) -> None:
    with pytest.raises(ValueError, match="UTC datetime|zero UTC offset"):
        GeocentricApparentEclipticLongitudes(instant, 10.0, 20.0)


@pytest.mark.parametrize("longitude", [-0.1, 360.0, float("nan"), float("inf"), float("-inf")])
def test_longitude_model_rejects_invalid_longitude(longitude) -> None:
    with pytest.raises(ValueError, match="finite number"):
        GeocentricApparentEclipticLongitudes(
            datetime(2026, 12, 18, tzinfo=timezone.utc), longitude, 20.0
        )


def test_sunrise_events_require_utc_and_valid_chronology() -> None:
    with pytest.raises(ValueError, match="sunrise < sunset < next sunrise"):
        SunriseDayEvents(
            datetime(2026, 12, 18, 6, tzinfo=timezone.utc),
            datetime(2026, 12, 18, 5, tzinfo=timezone.utc),
            datetime(2026, 12, 19, 6, tzinfo=timezone.utc),
        )


def test_sunrise_events_reject_non_utc_datetime() -> None:
    with pytest.raises(ValueError, match="zero UTC offset"):
        SunriseDayEvents(
            datetime(2026, 12, 18, 6, tzinfo=timezone(timedelta(hours=5, minutes=30))),
            datetime(2026, 12, 18, 12, tzinfo=timezone.utc),
            datetime(2026, 12, 19, 6, tzinfo=timezone.utc),
        )
