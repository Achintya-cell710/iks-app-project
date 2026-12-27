"""Parser tests for machine-readable NASA/JPL Horizons output."""
import pytest
from scripts.validate_horizons import parse_horizons_result

def test_parses_csv_observer_ecliptic_longitude_and_latitude():
    payload = {"result": "header\n$$SOE\n 2026-Dec-13 00:00:00.000, 262.123456, -0.123456\n$$EOE\n"}
    assert parse_horizons_result(payload) == pytest.approx((262.123456, -0.123456))

def test_normalises_longitude():
    payload = {"result": "$$SOE\n 2026-Dec-13 00:00:00.000, 361.5, 0.25\n$$EOE"}
    assert parse_horizons_result(payload) == pytest.approx((1.5, 0.25))

def test_rejects_api_error():
    with pytest.raises(RuntimeError, match="API error"):
        parse_horizons_result({"error": "bad query"})

def test_rejects_missing_data_block():
    with pytest.raises(RuntimeError, match="data block"):
        parse_horizons_result({"result": "no data"})
