"""Tests for location-aware Rahu Kaal calculation."""
from datetime import date, datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.astronomy.models import SunriseDayEvents
from app.main import app
from app.api.v1.endpoints import rahu_kaal as endpoint

client = TestClient(app)


class FakeProvider:
    def __init__(self):
        self.calls = []

    def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
        self.calls.append((local_date, latitude_deg, longitude_deg, timezone_name))
        sunrise = datetime.combine(local_date, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=1)
        return SunriseDayEvents(sunrise, sunrise + timedelta(hours=11), sunrise + timedelta(days=1))


def test_selected_city_uses_its_own_coordinates_and_timezone(monkeypatch):
    provider = FakeProvider()
    monkeypatch.setattr(endpoint, "get_astronomy_provider", lambda: provider)
    response = client.get("/api/v1/panchang/rahu-kaal", params={
        "date": "2027-01-04", "latitude": "19.0760", "longitude": "72.8777",
        "timezone": "Asia/Kolkata", "city": "Mumbai", "region": "Maharashtra",
        "country": "India",
    })
    assert response.status_code == 200
    body = response.json()
    assert provider.calls == [(date(2027, 1, 4), 19.076, 72.8777, "Asia/Kolkata")]
    assert body["location"]["city"] == "Mumbai"
    assert body["location"]["latitude"] == 19.076
    assert body["segment"] == 2
    assert body["status"] == "preview_only_unapproved"


def test_selected_city_rejects_invalid_coordinates():
    response = client.get("/api/v1/panchang/rahu-kaal", params={
        "date": "2027-01-04", "latitude": "91", "longitude": "72",
        "timezone": "Asia/Kolkata",
    })
    assert response.status_code == 400
