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
