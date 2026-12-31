"""Tests for weekday-based Rahu Kaal intervals."""
from datetime import date, datetime, timedelta, timezone
import pytest

from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal

UTC = timezone.utc
SUNRISE = datetime(2027, 1, 4, 1, 0, tzinfo=UTC)  # Monday, 06:30 IST
SUNSET = datetime(2027, 1, 4, 12, 0, tzinfo=UTC)  # 17:30 IST


@pytest.mark.parametrize("day,segment", [
    (date(2027, 1, 3), 8),  # Sunday
    (date(2027, 1, 4), 2),  # Monday
    (date(2027, 1, 5), 7),  # Tuesday
    (date(2027, 1, 6), 5),  # Wednesday
    (date(2027, 1, 7), 6),  # Thursday
    (date(2027, 1, 8), 4),  # Friday
    (date(2027, 1, 9), 3),  # Saturday
])
def test_weekday_selects_traditional_eighth(day, segment):
    # Keep sunrise/sunset on the requested local date for this weekday.
    start = datetime.combine(day, datetime.min.time(), tzinfo=UTC) + timedelta(hours=1)
    end = start + timedelta(hours=11)
    result = calculate_rahu_kaal(day, start, end, "Asia/Kolkata")
    assert result.segment == segment
    assert result.starts_at == start + timedelta(hours=11 * (segment - 1) / 8)
    assert result.ends_at == start + timedelta(hours=11 * segment / 8)
    assert result.duration_seconds == pytest.approx(11 * 3600 / 8)


def test_serialization_uses_local_iana_timezone():
    result = calculate_rahu_kaal(date(2027, 1, 4), SUNRISE, SUNSET, "Asia/Kolkata")
    payload = serialize_rahu_kaal(result)
    assert payload["starts_at"].endswith("+05:30")
    assert payload["ends_at"].endswith("+05:30")
    assert payload["segment"] == 2
    assert payload["duration_minutes"] == 82.5
    assert payload["status"] == "preview_only_unapproved"


def test_rejects_naive_solar_events():
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_rahu_kaal(date(2027, 1, 4), datetime(2027, 1, 4, 1), SUNSET, "Asia/Kolkata")


def test_rejects_non_utc_solar_events():
    local = SUNRISE.astimezone(timezone(timedelta(hours=5, minutes=30)))
    with pytest.raises(ValueError, match="UTC"):
        calculate_rahu_kaal(date(2027, 1, 4), local, SUNSET, "Asia/Kolkata")


def test_rejects_invalid_solar_order():
    with pytest.raises(ValueError, match="earlier than sunset"):
        calculate_rahu_kaal(date(2027, 1, 4), SUNSET, SUNRISE, "Asia/Kolkata")


def test_rejects_invalid_timezone():
    with pytest.raises(ValueError, match="IANA timezone"):
        calculate_rahu_kaal(date(2027, 1, 4), SUNRISE, SUNSET, "Not/A_Zone")
