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
