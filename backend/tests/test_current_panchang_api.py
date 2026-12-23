"""Tests for the partial current Panchang endpoint."""
from datetime import date, datetime, timezone

from fastapi.testclient import TestClient

from app.astronomy.models import GeocentricApparentEclipticLongitudes, SunriseDayEvents
from app.main import app
from app.api.v1.endpoints import panchang as endpoint

UTC = timezone.utc


class ControlledProvider:
    def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
        events = {
            date(2026, 12, 18): SunriseDayEvents(
                datetime(2026, 12, 18, 1, 30, tzinfo=UTC),
                datetime(2026, 12, 18, 12, 30, tzinfo=UTC),
                datetime(2026, 12, 19, 1, 31, tzinfo=UTC),
            ),
            date(2026, 12, 19): SunriseDayEvents(
                datetime(2026, 12, 19, 1, 31, tzinfo=UTC),
                datetime(2026, 12, 19, 12, 31, tzinfo=UTC),
                datetime(2026, 12, 20, 1, 32, tzinfo=UTC),
            ),
        }
        return events[local_date]

    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc, sun_longitude_deg=100.0,
            moon_longitude_deg=124.0 if instant_utc.hour >= 5 else 112.0,
        )


def test_current_endpoint_returns_sunrise_day_and_supported_values(monkeypatch):
    provider = ControlledProvider()
    monkeypatch.setattr(endpoint, "get_astronomy_provider", lambda request: provider)
    client = TestClient(app)
    response = client.get("/api/v1/panchang/current", params={
        "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata",
        "at": "2026-12-19T12:00:00+05:30",
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["date"] == "2026-12-19"
    assert payload["current"]["tithi"]["index"] == 3
    assert payload["udaya"]["tithi"]["index"] == 2
    assert payload["current"]["vara"] == {"index": 6, "name": "Saturday"}
    assert payload["current"]["nakshatra"]["index"] == 8
    assert payload["current"]["nakshatra"]["name"] == "Pushya"
    assert payload["current"]["yoga"]["index"] == 14
    assert payload["current"]["yoga"]["name"] == "Harshana"
    assert payload["current"]["karana"] is None
    assert payload["convention"]["status"] == "draft"\n    assert payload["convention"]["ayanamsha"] == "Lahiri (Chitrapaksha)"
    assert len(payload["warnings"]) == 3


def test_current_endpoint_rejects_timestamp_offset_mismatch_before_provider_load(monkeypatch):
    def should_not_load(_request):
        raise AssertionError("provider must not be loaded for invalid input")
    monkeypatch.setattr(endpoint, "get_astronomy_provider", should_not_load)
    client = TestClient(app)
    response = client.get("/api/v1/panchang/current", params={
        "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata",
        "at": "2026-12-19T12:00:00+00:00",
    })
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "TIMESTAMP_OFFSET_MISMATCH"


def test_current_endpoint_fails_closed_without_configured_kernel(monkeypatch):
    def unavailable(_request):
        from app.core.errors import APIError
        raise APIError(503, "ASTRONOMY_PROVIDER_UNAVAILABLE", "No local kernel configured.")
    monkeypatch.setattr(endpoint, "get_astronomy_provider", unavailable)
    client = TestClient(app)
    response = client.get("/api/v1/panchang/current", params={
        "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata",
        "at": "2026-12-19T12:00:00+05:30",
    })
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ASTRONOMY_PROVIDER_UNAVAILABLE"


def test_current_endpoint_rejects_non_rfc3339_timestamp(monkeypatch):
    def should_not_load(_request):
        raise AssertionError("provider must not load for malformed timestamp")
    monkeypatch.setattr(endpoint, "get_astronomy_provider", should_not_load)
    client = TestClient(app)
    for malformed in ("2026-12-19 12:00:00+05:30", "2026-12-19T12:00+05:30", "2026-12-19T12:00:00"):
        response = client.get("/api/v1/panchang/current", params={
            "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata",
            "at": malformed,
        })
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "INVALID_TIMESTAMP"


def test_current_endpoint_maps_unexpected_provider_failure_to_503(monkeypatch):
    class BrokenProvider(ControlledProvider):
        def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
            raise RuntimeError("internal provider detail")
    monkeypatch.setattr(endpoint, "get_astronomy_provider", lambda request: BrokenProvider())
    client = TestClient(app)
    response = client.get("/api/v1/panchang/current", params={
        "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata",
        "at": "2026-12-19T12:00:00+05:30",
    })
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ASTRONOMY_CALCULATION_UNAVAILABLE"
    assert "internal provider detail" not in response.text
