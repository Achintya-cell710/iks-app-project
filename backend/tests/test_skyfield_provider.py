"""Unit tests for Skyfield adapter input validation and local data policy."""
from datetime import date, datetime, timedelta, timezone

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
        SkyfieldAstronomyProvider.from_file(tmp_path / "de440s.bsp", "0" * 64)


def test_from_file_requires_trusted_sha256(tmp_path) -> None:
    kernel = tmp_path / "de440s.bsp"
    kernel.write_bytes(b"not a real ephemeris")
    with pytest.raises(ValueError, match="SHA-256 checksum is required"):
        SkyfieldAstronomyProvider.from_file(kernel, "not-a-checksum")


def test_from_file_rejects_checksum_mismatch_before_loading(tmp_path) -> None:
    kernel = tmp_path / "de440s.bsp"
    kernel.write_bytes(b"not a real ephemeris")
    with pytest.raises(ValueError, match="checksum mismatch"):
        SkyfieldAstronomyProvider.from_file(kernel, "0" * 64)


def test_unexpected_position_calculation_error_is_not_misreported_as_coverage() -> None:
    from types import SimpleNamespace

    provider = object.__new__(SkyfieldAstronomyProvider)
    provider._timescale = SimpleNamespace(from_datetime=lambda _instant: object())

    def fail_at(_time):
        raise RuntimeError("unexpected provider defect")

    provider._earth = SimpleNamespace(at=fail_at)
    provider._sun = object()
    provider._moon = object()

    with pytest.raises(RuntimeError, match="unexpected provider defect"):
        provider.apparent_geocentric_ecliptic_longitudes(
            datetime(2026, 12, 18, 6, 0, tzinfo=timezone.utc)
        )


def test_local_midnight_uses_dst_aware_timezone_boundaries() -> None:
    from datetime import date
    from zoneinfo import ZoneInfo

    provider = object.__new__(SkyfieldAstronomyProvider)
    zone = ZoneInfo("America/New_York")

    before_spring_transition = provider._local_midnight(date(2027, 3, 14), zone)
    after_spring_transition = provider._local_midnight(date(2027, 3, 15), zone)
    before_fall_transition = provider._local_midnight(date(2027, 11, 7), zone)
    after_fall_transition = provider._local_midnight(date(2027, 11, 8), zone)

    assert (after_spring_transition.astimezone(timezone.utc)
            - before_spring_transition.astimezone(timezone.utc)) == timedelta(hours=23)
    assert (after_fall_transition.astimezone(timezone.utc)
            - before_fall_transition.astimezone(timezone.utc)) == timedelta(hours=25)


def test_local_midnight_keeps_indian_timezone_offset_stable() -> None:
    from datetime import date
    from zoneinfo import ZoneInfo

    provider = object.__new__(SkyfieldAstronomyProvider)
    zone = ZoneInfo("Asia/Kolkata")

    first = provider._local_midnight(date(2027, 1, 1), zone)
    following = provider._local_midnight(date(2027, 1, 2), zone)

    assert first.utcoffset() == timedelta(hours=5, minutes=30)
    assert following.utcoffset() == timedelta(hours=5, minutes=30)
    assert (following.astimezone(timezone.utc)
            - first.astimezone(timezone.utc)) == timedelta(hours=24)


@pytest.mark.parametrize(
    ("local_date", "timezone_name", "expected_hours"),
    [
        (date(2027, 3, 14), "America/New_York", 23),
        (date(2027, 11, 7), "America/New_York", 25),
        (date(2027, 1, 1), "Asia/Kolkata", 24),
    ],
)
def test_sunrise_day_searches_each_local_calendar_day_window(
    monkeypatch, local_date, timezone_name, expected_hours
) -> None:
    from types import SimpleNamespace
    from zoneinfo import ZoneInfo
    from app.astronomy.models import SunriseDayEvents

    provider = object.__new__(SkyfieldAstronomyProvider)
    provider._earth = SimpleNamespace(__add__=lambda self, _location: self)
    # Special methods are resolved on the class, so use a tiny explicit observer.
    class Earth:
        def __add__(self, _location):
            return self
    provider._earth = Earth()
    provider._sun = object()
    provider._horizon_degrees = -0.8333333333333334

    import skyfield.api
    monkeypatch.setattr(
        skyfield.api.wgs84,
        "latlon",
        lambda **_kwargs: object(),
    )
    class FakeSkyfieldTime:
        def __init__(self, value):
            self.value = value
        def utc_datetime(self):
            return self.value
    class FakeTimescale:
        def from_datetime(self, value):
            return FakeSkyfieldTime(value.astimezone(timezone.utc))
    provider._timescale = FakeTimescale()

    windows = []
    event_values = iter([
        datetime(2027, 1, 1, 10, 0, tzinfo=timezone.utc),
        datetime(2027, 1, 1, 20, 0, tzinfo=timezone.utc),
        datetime(2027, 1, 2, 10, 0, tzinfo=timezone.utc),
    ])
    def find_event(_observer, _target, start_local, end_local, rising):
        windows.append((start_local, end_local, rising))
        return next(event_values)
    monkeypatch.setattr(provider, "_find_event", find_event)

    result = provider.sunrise_day(
        local_date=local_date,
        latitude_deg=18.52,
        longitude_deg=73.85,
        timezone_name=timezone_name,
    )

    zone = ZoneInfo(timezone_name)
    assert len(windows) == 3
    assert windows[0][0] == datetime.combine(local_date, datetime.min.time(), tzinfo=zone)
    assert windows[0][1] == datetime.combine(local_date + timedelta(days=1), datetime.min.time(), tzinfo=zone)
    assert windows[1] == (windows[0][0], windows[0][1], False)
    assert windows[2][0] == windows[0][1]
    assert windows[2][1] == datetime.combine(local_date + timedelta(days=2), datetime.min.time(), tzinfo=zone)
    assert windows[0][1].astimezone(timezone.utc) - windows[0][0].astimezone(timezone.utc) == timedelta(hours=expected_hours)
    assert isinstance(result, SunriseDayEvents)


@pytest.mark.parametrize(
    ("latitude", "longitude", "timezone_name", "message"),
    [
        (90.1, 73.85, "Asia/Kolkata", "latitude_deg"),
        (-90.1, 73.85, "Asia/Kolkata", "latitude_deg"),
        (18.52, 180.1, "Asia/Kolkata", "longitude_deg"),
        (18.52, -180.1, "Asia/Kolkata", "longitude_deg"),
        (18.52, 73.85, "Not/A_Real_Zone", "valid IANA timezone"),
    ],
)
def test_sunrise_day_rejects_invalid_location_or_timezone(
    latitude, longitude, timezone_name, message
) -> None:
    provider = object.__new__(SkyfieldAstronomyProvider)

    with pytest.raises(ValueError, match=message):
        provider.sunrise_day(
            local_date=date(2027, 1, 1),
            latitude_deg=latitude,
            longitude_deg=longitude,
            timezone_name=timezone_name,
        )
