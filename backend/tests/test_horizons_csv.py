"""Regression tests for strict named-column Horizons parsing."""
import pytest
from app.astronomy.horizons_csv import parse_quantity_31

def test_parses_ecliptic_columns_after_jd_and_empty_fields():
    payload={"result":"""Date__(UT)__HR:MN, R.A._(ICRF), DEC_(ICRF), ObsEcLon, ObsEcLat,
$$SOE
2026-Dec-13 00:00, , , 262.123456, -0.123456,
$$EOE
"""}
    assert parse_quantity_31(payload)==pytest.approx((262.123456,-0.123456))

def test_rejects_missing_named_columns():
    with pytest.raises(RuntimeError,match="missing named"):
        parse_quantity_31({"result":"Date, value\n$$SOE\n2026, 2\n$$EOE"})

def test_rejects_non_numeric_values():
    with pytest.raises(RuntimeError,match="not numeric"):
        parse_quantity_31({"result":"Date, ObsEcLon, ObsEcLat\n$$SOE\n2026, N/A, 0\n$$EOE"})

def test_rejects_api_error():
    with pytest.raises(RuntimeError,match="API error"):
        parse_quantity_31({"error":"bad query"})
