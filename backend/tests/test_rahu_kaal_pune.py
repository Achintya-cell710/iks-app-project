"""Tests for Rahu Kaal arithmetic and Pune-only pilot service."""
from datetime import date, datetime, timedelta, timezone

import pytest

from app.astronomy.models import SunriseDayEvents
from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal
from app.calculations.rahu_kaal_service import calculate_pune_rahu_kaal
from app.locations.rahu_kaal_pilot import PUNE_LOCATION

UTC = timezone.utc


@pytest.mark.parametrize("day,segment", [
    (date(2027, 1, 3), 8), (date(2027, 1, 4), 2),
    (date(2027, 1, 5), 7), (date(2027, 1, 6), 5),
    (date(2027, 1, 7), 6), (date(2027, 1, 8), 4),
    (date(2027, 1, 9), 3),
])
def test_weekday_mapping_and_eighths(day, segment):
    sunrise = datetime.combine(day, datetime.min.time(), tzinfo=UTC) + timedelta(hours=1)
    sunset = sunrise + timedelta(hours=11)
    result = calculate_rahu_kaal(day, sunrise, sunset, "Asia/Kolkata")
    assert result.segment == segment
    assert result.starts_at == sunrise + timedelta(seconds=11 * 3600 * (segment - 1) / 8)
    assert result.ends_at == sunrise + timedelta(seconds=11 * 3600 * segment / 8)
    assert result.duration_seconds == pytest.approx(11 * 3600 / 8)


def test_pune_timezone_serialization_and_location_profile():
    day = date(2027, 1, 4)
    sunrise = datetime(2027, 1, 4, 1, 0, tzinfo=UTC)
    sunset = datetime(2027, 1, 4, 12, 0, tzinfo=UTC)
    result = calculate_rahu_kaal(day, sunrise, sunset, PUNE_LOCATION["timezone"])
    payload = serialize_rahu_kaal(result)
    assert payload["starts_at"].endswith("+05:30")
    assert payload["ends_at"].endswith("+05:30")
    assert payload["duration_seconds"] == 4950
    assert payload["status"] == "preview_only_unapproved"
    assert PUNE_LOCATION["city"] == "Pune"
    assert PUNE_LOCATION["timezone"] == "Asia/Kolkata"


def test_rejects_naive_non_utc_and_wrong_local_date_inputs():
    day = date(2027, 1, 4)
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_rahu_kaal(day, datetime(2027, 1, 4, 1), datetime(2027, 1, 4, 12, tzinfo=UTC), "Asia/Kolkata")
    local = datetime(2027, 1, 4, 6, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    with pytest.raises(ValueError, match="UTC"):
        calculate_rahu_kaal(day, local, datetime(2027, 1, 4, 12, tzinfo=UTC), "Asia/Kolkata")
    with pytest.raises(ValueError, match="sunrise must belong"):
        calculate_rahu_kaal(day, datetime(2027, 1, 3, 20, tzinfo=UTC), datetime(2027, 1, 4, 12, tzinfo=UTC), "Asia/Kolkata")


def test_rejects_invalid_order_and_timezone():
    day = date(2027, 1, 4)
    sunrise = datetime(2027, 1, 4, 1, tzinfo=UTC)
    sunset = datetime(2027, 1, 4, 12, tzinfo=UTC)
    with pytest.raises(ValueError, match="earlier than sunset"):
        calculate_rahu_kaal(day, sunset, sunrise, "Asia/Kolkata")
    with pytest.raises(ValueError, match="IANA timezone"):
        calculate_rahu_kaal(day, sunrise, sunset, "Mars/Olympus")


class FakePuneProvider:
    def __init__(self):
        self.args = None

    def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
        self.args = (local_date, latitude_deg, longitude_deg, timezone_name)
        sunrise = datetime.combine(local_date, datetime.min.time(), tzinfo=UTC) + timedelta(hours=1)
        return SunriseDayEvents(
            sunrise_utc=sunrise,
            sunset_utc=sunrise + timedelta(hours=11),
            next_sunrise_utc=sunrise + timedelta(days=1),
        )

    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        raise AssertionError("Rahu Kaal does not require lunar/solar longitude calculations")


def test_pune_service_uses_only_pune_coordinates_and_local_solar_events():
    provider = FakePuneProvider()
    payload = calculate_pune_rahu_kaal(provider, date(2027, 1, 4))
    assert provider.args == (
        date(2027, 1, 4), 18.5204, 73.8567, "Asia/Kolkata"
    )
    assert payload["location"]["city"] == "Pune"
    assert payload["segment"] == 2
    assert payload["status"] == "preview_only_unapproved"
