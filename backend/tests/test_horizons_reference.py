"""Optional integration checks against archived JPL Horizons reference values.

Set IKS_DE440S_PATH to a locally provisioned de440s.bsp file to enable these
checks. The test never downloads ephemeris data.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pytest

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider
from app.calculations.tithi import tithi_index


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "jpl_horizons_tithi_boundaries.json"
EPHEMERIS_PATH = os.environ.get("IKS_DE440S_PATH")


def _circular_difference_deg(actual: float, expected: float) -> float:
    """Smallest absolute angular difference in degrees."""
    return abs((actual - expected + 180.0) % 360.0 - 180.0)


def _load_fixture() -> dict:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def horizons_data() -> dict:
    return _load_fixture()


@pytest.fixture(scope="module")
def skyfield_provider() -> SkyfieldAstronomyProvider:
    if not EPHEMERIS_PATH:
        pytest.skip("Set IKS_DE440S_PATH to run DE440s/Horizons integration checks.")
    path = Path(EPHEMERIS_PATH).expanduser()
    if not path.is_file():
        pytest.fail(f"IKS_DE440S_PATH does not exist: {path}")
    return SkyfieldAstronomyProvider.from_file(path)


def test_horizons_fixture_has_documented_provenance(horizons_data: dict) -> None:
    reference = horizons_data["reference"]
    assert reference["provider"] == "JPL Horizons"
    assert reference["ephemeris"] == "DE441"
    assert reference["center"] == "geocentric"
    assert reference["displayed_longitude_precision_decimal_places"] == 7
    assert reference["comparison_tolerance_arcseconds"] == pytest.approx(0.1)
    assert len(horizons_data["cases"]) == 3
    for case in horizons_data["cases"]:
        assert tithi_index(
            case["sun_longitude_deg"], case["moon_longitude_deg"]
        ) == case["expected_tithi_index_at_boundary"]


@pytest.mark.parametrize(
    "case",
    _load_fixture()["cases"],
    ids=lambda case: case["id"],
)
def test_skyfield_longitudes_match_archived_horizons_values(
    case: dict,
    horizons_data: dict,
    skyfield_provider: SkyfieldAstronomyProvider,
) -> None:
    instant = datetime.fromisoformat(case["instant_utc"])
    assert instant.tzinfo is not None
    assert instant.utcoffset() == timezone.utc.utcoffset(instant)

    actual = skyfield_provider.apparent_geocentric_ecliptic_longitudes(
        instant.astimezone(timezone.utc)
    )
    tolerance_deg = (
        horizons_data["reference"]["comparison_tolerance_arcseconds"] / 3600.0
    )

    assert _circular_difference_deg(
        actual.sun_longitude_deg, case["sun_longitude_deg"]
    ) <= tolerance_deg
    assert _circular_difference_deg(
        actual.moon_longitude_deg, case["moon_longitude_deg"]
    ) <= tolerance_deg
