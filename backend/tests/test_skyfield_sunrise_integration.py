"""Optional real-kernel sunrise smoke tests.

These tests exercise Skyfield's actual solar-event search, not a controlled
event stub. They run only when IKS_DE440S_PATH points to a pre-provisioned
DE440s kernel. They check event ordering and local-date assignment; they are
not independent accuracy/reference tests and do not approve the provider's
candidate sunrise horizon convention.
"""
from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from app.astronomy.errors import SolarEventUnavailableError
from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider


_KERNEL = os.environ.get("IKS_DE440S_PATH")
pytestmark = pytest.mark.skipif(
    not _KERNEL or not Path(_KERNEL).is_file(),
    reason="Set IKS_DE440S_PATH to a pre-provisioned de440s.bsp to run real-kernel tests.",
)


@pytest.fixture(scope="module")
def provider() -> SkyfieldAstronomyProvider:
    assert _KERNEL is not None
    return SkyfieldAstronomyProvider.from_file(_KERNEL)


@pytest.mark.parametrize(
    ("local_date", "latitude", "longitude", "timezone_name"),
    [
        (date(2026, 12, 18), 18.5204, 73.8567, "Asia/Kolkata"),
        # US spring-forward date: local midnight bounds span 23 elapsed hours.
        (date(2026, 3, 8), 40.7128, -74.0060, "America/New_York"),
        # US fall-back date: local midnight bounds span 25 elapsed hours.
        (date(2026, 11, 1), 40.7128, -74.0060, "America/New_York"),
    ],
)
def test_real_kernel_returns_ordered_sunrise_day_events(
    provider: SkyfieldAstronomyProvider,
    local_date: date,
    latitude: float,
    longitude: float,
    timezone_name: str,
) -> None:
    events = provider.sunrise_day(local_date, latitude, longitude, timezone_name)
    zone = ZoneInfo(timezone_name)

    assert events.sunrise_utc.tzinfo is not None
    assert events.sunset_utc.tzinfo is not None
    assert events.next_sunrise_utc.tzinfo is not None
    assert events.sunrise_utc.utcoffset() == timedelta(0)
    assert events.sunset_utc.utcoffset() == timedelta(0)
    assert events.next_sunrise_utc.utcoffset() == timedelta(0)
    assert events.sunrise_utc < events.sunset_utc < events.next_sunrise_utc

    # Event search windows are local civil dates, even when UTC dates differ.
    assert events.sunrise_utc.astimezone(zone).date() == local_date
    assert events.sunset_utc.astimezone(zone).date() == local_date
    assert events.next_sunrise_utc.astimezone(zone).date() == local_date + timedelta(days=1)


def test_real_kernel_reports_missing_polar_sunrise(
    provider: SkyfieldAstronomyProvider,
) -> None:
    # At 89°N in December there is no sunrise. Fail closed; never invent one.
    with pytest.raises(SolarEventUnavailableError):
        provider.sunrise_day(date(2026, 12, 18), 89.0, 0.0, "UTC")
