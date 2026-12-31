from datetime import date, datetime, timezone

import pytest

from scripts.validate_sunrise_sunset_usno import parse_usno_solar_events


def test_parse_usno_rise_and_set_to_utc_instants():
    payload = {
        "properties": {
            "data": {
                "sundata": [
                    {"phen": "Begin Civil Twilight", "time": "06:12"},
                    {"phen": "Rise", "time": "06:35"},
                    {"phen": "Transit", "time": "12:42"},
                    {"phen": "Set", "time": "18:49"},
                ]
            }
        }
    }

    sunrise, sunset = parse_usno_solar_events(payload, date(2027, 3, 20), "Asia/Kolkata")

    assert sunrise == datetime(2027, 3, 20, 1, 5, tzinfo=timezone.utc)
    assert sunset == datetime(2027, 3, 20, 13, 19, tzinfo=timezone.utc)


def test_parse_usno_rejects_missing_sunrise_or_sunset():
    with pytest.raises(RuntimeError, match="exactly one sunrise and one sunset"):
        parse_usno_solar_events(
            {"properties": {"data": {"sundata": [{"phen": "Rise", "time": "06:30"}]}}},
            date(2027, 3, 20),
            "Asia/Kolkata",
        )


def test_parse_usno_rejects_api_error():
    with pytest.raises(RuntimeError, match="USNO API error"):
        parse_usno_solar_events({"error": "invalid coordinates"}, date(2027, 3, 20), "Asia/Kolkata")


def test_parse_usno_rejects_duplicate_sunrise():
    payload = {
        "properties": {
            "data": {
                "sundata": [
                    {"phen": "Rise", "time": "06:30"},
                    {"phen": "Rise", "time": "06:31"},
                    {"phen": "Set", "time": "18:30"},
                ]
            }
        }
    }
    with pytest.raises(RuntimeError, match="duplicate solar rise"):
        parse_usno_solar_events(payload, date(2027, 3, 20), "Asia/Kolkata")
