"""API tests for the Pune-only Rahu Kaal pilot."""
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.api.v1.endpoints import rahu_kaal as rahu_endpoint
from app.astronomy.models import SunriseDayEvents

client = TestClient(app)


def test_pune_endpoint_fails_closed_when_astronomy_provider_missing(monkeypatch):
    monkeypatch.setattr(rahu_endpoint, "get_astronomy_provider", lambda: None)
    response = client.get("/api/v1/panchang/rahu-kaal/pune", params={"date": "2027-01-04"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ASTRONOMY_PROVIDER_UNAVAILABLE"


def test_pune_endpoint_returns_preview_from_local_provider(monkeypatch):
    class FakeProvider:
        def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
            assert (latitude_deg, longitude_deg, timezone_name) == (
                18.5204, 73.8567, "Asia/Kolkata"
            )
            sunrise = datetime.combine(local_date, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=1)
            return SunriseDayEvents(
                sunrise_utc=sunrise,
                sunset_utc=sunrise + timedelta(hours=11),
                next_sunrise_utc=sunrise + timedelta(days=1),
            )

    monkeypatch.setattr(rahu_endpoint, "get_astronomy_provider", lambda: FakeProvider())
    response = client.get("/api/v1/panchang/rahu-kaal/pune", params={"date": "2027-01-04"})
    assert response.status_code == 200
    body = response.json()
    assert body["location"]["city"] == "Pune"
    assert body["location"]["latitude"] == 18.5204
    assert body["location"]["longitude"] == 73.8567
    assert body["timezone"] == "Asia/Kolkata"
    assert body["segment"] == 2
    assert body["status"] == "preview_only_unapproved"


def test_pune_endpoint_rejects_invalid_date():
    response = client.get("/api/v1/panchang/rahu-kaal/pune", params={"date": "not-a-date"})
    assert response.status_code == 400
