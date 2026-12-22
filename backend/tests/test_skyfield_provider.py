"""Unit tests for Skyfield adapter input validation and local data policy."""
from datetime import datetime, timedelta, timezone

import pytest

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider


def test_position_request_requires_timezone_aware_datetime() -> None:
    provider = object.__new__(SkyfieldAstronomyProvider)
    with pytest.raises(ValueError, match="timezone-aware"):
        provider.apparent_geocentric_ecliptic_longitudes(datetime(2026, 12, 18, 6, 0))


def test_position_request_requires_utc_offset() -> None:
    provider = object.__new__(SkyfieldAstronomyProvider)
    with pytest.raises(ValueError, match="zero UTC offset"):
        provider.apparent_geocentric_ecliptic_longitudes(
            datetime(2026, 12, 18, 11, 30, tzinfo=timezone.utc).astimezone(
                timezone(timedelta(hours=5, minutes=30))
            )
        )


def test_from_file_requires_preprovisioned_kernel(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="Ephemeris file does not exist"):
        SkyfieldAstronomyProvider.from_file(tmp_path / "de440s.bsp")


from datetime import date
from types import SimpleNamespace
import sys

from app.astronomy.errors import SolarEventUnavailableError
from app.astronomy.skyfield_provider import SUNRISE_HORIZON_DEGREES


class _FakeEarth:
    def __add__(self, location):
        return ("observer", location)


class _FakeWgs84:
    @staticmethod
    def latlon(**kwargs):
        return kwargs


def _provider_with_event_stub(monkeypatch, event_fn):
    monkeypatch.setitem(sys.modules, "skyfield.api", SimpleNamespace(wgs84=_FakeWgs84))
    provider = object.__new__(SkyfieldAstronomyProvider)
    provider._earth = _FakeEarth()
    provider._sun = "sun"
    provider._find_event = event_fn
    return provider


def test_sunrise_day_uses_local_date_windows_and_returns_utc_events(monkeypatch) -> None:
    calls = []
    events = iter([
        datetime(2026, 12, 18, 1, 30, tzinfo=timezone.utc),
        datetime(2026, 12, 18, 11, 45, tzinfo=timezone.utc),
        datetime(2026, 12, 19, 1, 31, tzinfo=timezone.utc),
    ])

    def find_event(observer, target, start, end, rising):
        calls.append((start, end, rising))
        return next(events)

    provider = _provider_with_event_stub(monkeypatch, find_event)
    result = provider.sunrise_day(date(2026, 12, 18), 18.5204, 73.8567, "Asia/Kolkata")

    assert result.sunrise_utc == datetime(2026, 12, 18, 1, 30, tzinfo=timezone.utc)
    assert result.sunset_utc == datetime(2026, 12, 18, 11, 45, tzinfo=timezone.utc)
    assert result.next_sunrise_utc == datetime(2026, 12, 19, 1, 31, tzinfo=timezone.utc)
    assert calls[0][0].isoformat() == "2026-12-18T00:00:00+05:30"
    assert calls[0][1].isoformat() == "2026-12-19T00:00:00+05:30"
    assert calls[2][0].isoformat() == "2026-12-19T00:00:00+05:30"
    assert calls[2][1].isoformat() == "2026-12-20T00:00:00+05:30"


def test_sunrise_day_handles_dst_length_local_day(monkeypatch) -> None:
    calls = []
    events = iter([
        datetime(2026, 3, 8, 11, 0, tzinfo=timezone.utc),
        datetime(2026, 3, 8, 23, 0, tzinfo=timezone.utc),
        datetime(2026, 3, 9, 10, 59, tzinfo=timezone.utc),
    ])

    def find_event(observer, target, start, end, rising):
        calls.append((start, end))
        return next(events)

    provider = _provider_with_event_stub(monkeypatch, find_event)
    result = provider.sunrise_day(date(2026, 3, 8), 40.7128, -74.006, "America/New_York")

    assert result.sunrise_utc < result.sunset_utc < result.next_sunrise_utc
    assert (calls[0][1].utcoffset().total_seconds() - calls[0][0].utcoffset().total_seconds()) == 3600
    assert calls[0][0].isoformat() == "2026-03-08T00:00:00-05:00"
    assert calls[0][1].isoformat() == "2026-03-09T00:00:00-04:00"


@pytest.mark.parametrize("latitude,longitude", [
    (91, 0), (-91, 0), (0, 181), (0, -181),
    (float("nan"), 0), (float("inf"), 0), (float("-inf"), 0),
    (0, float("nan")), (0, float("inf")), (0, float("-inf")),
    (True, 0), (0, False),
])
def test_sunrise_day_rejects_invalid_coordinates(monkeypatch, latitude, longitude) -> None:
    provider = _provider_with_event_stub(monkeypatch, lambda *args, **kwargs: None)
    with pytest.raises(ValueError):
        provider.sunrise_day(date(2026, 12, 18), latitude, longitude, "Asia/Kolkata")


def test_sunrise_day_rejects_invalid_timezone(monkeypatch) -> None:
    provider = _provider_with_event_stub(monkeypatch, lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match="valid IANA timezone"):
        provider.sunrise_day(date(2026, 12, 18), 18.5, 73.8, "Not/A_Zone")


def test_sunrise_day_preserves_no_event_result(monkeypatch) -> None:
    def no_event(*args, **kwargs):
        raise SolarEventUnavailableError("No sunrise")

    provider = _provider_with_event_stub(monkeypatch, no_event)
    with pytest.raises(SolarEventUnavailableError, match="No sunrise"):
        provider.sunrise_day(date(2026, 12, 18), 89.0, 0.0, "UTC")


def test_sunrise_horizon_is_explicit_planning_constant() -> None:
    assert SUNRISE_HORIZON_DEGREES == pytest.approx(-0.8333333333333334)


@pytest.mark.parametrize("horizon", [
    float("nan"), float("inf"), float("-inf"), -91.0, 91.0, True, "invalid",
])
def test_provider_rejects_invalid_horizon_configuration(horizon) -> None:
    with pytest.raises(ValueError, match="horizon_degrees"):
        SkyfieldAstronomyProvider(
            {"earth": object(), "sun": object(), "moon": object()},
            object(),
            horizon_degrees=horizon,
        )


def test_provider_rejects_datetime_where_local_date_is_required(monkeypatch) -> None:
    provider = _provider_with_event_stub(monkeypatch, lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match="local_date must be a date"):
        provider.sunrise_day(
            datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc),
            18.5,
            73.8,
            "Asia/Kolkata",
        )
