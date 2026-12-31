"""Deterministic weekday, season-length, and timezone-boundary tests for Rahu Kaal.

These tests validate the eighth-of-day algorithm using controlled solar-event inputs.
They do not validate the astronomy provider or claim observed sunrise/sunset accuracy.
"""
from datetime import date, datetime, timedelta, timezone

import pytest

from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal


IST = timezone(timedelta(hours=5, minutes=30))


@pytest.mark.parametrize(
    ("local_date", "expected_segment"),
    [
        (date(2027, 1, 4), 2),  # Monday
        (date(2027, 1, 5), 7),  # Tuesday
        (date(2027, 1, 6), 5),  # Wednesday
        (date(2027, 1, 7), 6),  # Thursday
        (date(2027, 1, 8), 4),  # Friday
        (date(2027, 1, 9), 3),  # Saturday
        (date(2027, 1, 10), 8), # Sunday
    ],
)
def test_weekday_mapping_selects_expected_daylight_eighth(local_date, expected_segment):
    sunrise = datetime(2027, 1, 4, 0, 30, tzinfo=timezone.utc)
    sunset = sunrise + timedelta(hours=12)
    result = calculate_rahu_kaal(local_date, sunrise, sunset, "Asia/Kolkata")

    assert result.segment == expected_segment
    assert result.duration_seconds == 5400
    assert result.starts_at == sunrise + timedelta(seconds=5400 * (expected_segment - 1))
    assert result.ends_at == sunrise + timedelta(seconds=5400 * expected_segment)


@pytest.mark.parametrize(
    ("local_date", "sunrise_local", "sunset_local"),
    [
        (date(2027, 3, 20), (6, 20), (18, 25)),  # near March equinox
        (date(2027, 6, 21), (5, 55), (19, 15)),  # near June solstice
        (date(2027, 9, 22), (6, 10), (18, 20)),  # near September equinox
        (date(2027, 12, 21), (7, 05), (17, 55)), # near December solstice
    ],
)
def test_seasonal_daylight_lengths_are_divided_into_eight_equal_parts(
    local_date, sunrise_local, sunset_local
):
    sunrise = datetime(
        local_date.year, local_date.month, local_date.day,
        sunrise_local[0], sunrise_local[1], tzinfo=IST
    ).astimezone(timezone.utc)
    sunset = datetime(
        local_date.year, local_date.month, local_date.day,
        sunset_local[0], sunset_local[1], tzinfo=IST
    ).astimezone(timezone.utc)

    result = calculate_rahu_kaal(local_date, sunrise, sunset, "Asia/Kolkata")
    daylight = (sunset - sunrise).total_seconds()

    assert result.duration_seconds == pytest.approx(daylight / 8)
    assert result.starts_at - sunrise == pytest.approx(
        timedelta(seconds=daylight * (result.segment - 1) / 8)
    )
    assert result.ends_at - result.starts_at == pytest.approx(
        timedelta(seconds=daylight / 8)
    )
    assert result.ends_at <= sunset


def test_serialized_times_keep_requested_local_date_and_timezone():
    local_date = date(2027, 1, 4)
    sunrise = datetime(2027, 1, 4, 0, 30, tzinfo=timezone.utc)
    sunset = datetime(2027, 1, 4, 12, 30, tzinfo=timezone.utc)

    payload = serialize_rahu_kaal(
        calculate_rahu_kaal(local_date, sunrise, sunset, "Asia/Kolkata")
    )

    assert payload["local_date"] == "2027-01-04"
    assert payload["timezone"] == "Asia/Kolkata"
    assert payload["sunrise"].endswith("+05:30")
    assert payload["sunset"].endswith("+05:30")
    assert payload["status"] == "preview_only_unapproved"


def test_rejects_sunset_that_falls_on_the_next_local_date():
    local_date = date(2027, 1, 4)
    sunrise = datetime(2027, 1, 4, 0, 30, tzinfo=timezone.utc)
    next_local_day_sunset = datetime(2027, 1, 4, 19, 0, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="sunset must belong"):
        calculate_rahu_kaal(
            local_date, sunrise, next_local_day_sunset, "Asia/Kolkata"
        )


def test_rejects_naive_solar_event_datetimes():
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_rahu_kaal(
            date(2027, 1, 4),
            datetime(2027, 1, 4, 6, 0),
            datetime(2027, 1, 4, 18, 0, tzinfo=timezone.utc),
            "Asia/Kolkata",
        )


def test_rejects_unknown_iana_timezone():
    sunrise = datetime(2027, 1, 4, 0, 30, tzinfo=timezone.utc)
    sunset = sunrise + timedelta(hours=12)

    with pytest.raises(ValueError, match="valid IANA timezone"):
        calculate_rahu_kaal(date(2027, 1, 4), sunrise, sunset, "Not/A_Timezone")
