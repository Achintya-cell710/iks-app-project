"""Tests for location input validation and API behaviour."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_location_validation_accepts_valid_pune_location() -> None:
    response = client.post(
        "/api/v1/location/validate",
        json={
            "latitude": 18.5204,
            "longitude": 73.8567,
            "timezone": "Asia/Kolkata",
            "location_label": "Pune, Maharashtra, India",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "latitude": 18.5204,
        "longitude": 73.8567,
        "timezone": "Asia/Kolkata",
        "location_label": "Pune, Maharashtra, India",
    }


def test_location_validation_rejects_out_of_range_coordinates() -> None:
    response = client.post(
        "/api/v1/location/validate",
        json={
            "latitude": 91,
            "longitude": 73.8567,
            "timezone": "Asia/Kolkata",
        },
    )

    assert response.status_code == 422


def test_location_validation_rejects_unknown_timezone() -> None:
    response = client.post(
        "/api/v1/location/validate",
        json={
            "latitude": 18.5204,
            "longitude": 73.8567,
            "timezone": "Mars/Olympus_Mons",
        },
    )

    assert response.status_code == 422


def test_location_validation_rejects_missing_timezone() -> None:
    response = client.post(
        "/api/v1/location/validate",
        json={"latitude": 18.5204, "longitude": 73.8567},
    )

    assert response.status_code == 422
