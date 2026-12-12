# API Contract Draft — Location Foundation

> Status: Draft for backend/frontend review. This contract is not approved for frontend integration.
> Branch: `feature/backend-location-foundation`

## Purpose

Accept and validate a location selected by the client before location-aware Panchang and Hora services are implemented.

The client is responsible for requesting device location permission or providing coordinates from a manual place search. The backend validates coordinates and the supplied IANA timezone. This endpoint does not perform geocoding or astronomical calculations.

## Validate selected location

- Method: `POST`
- Path: `/api/v1/location/validate`
- Content type: `application/json`

### Request

```json
{
  "latitude": 18.5204,
  "longitude": 73.8567,
  "timezone": "Asia/Kolkata",
  "location_label": "Pune, Maharashtra, India"
}
```

| Field | Type | Required | Rules |
|---|---|---:|---|
| `latitude` | number | Yes | -90 through 90, decimal degrees |
| `longitude` | number | Yes | -180 through 180, decimal degrees |
| `timezone` | string | Yes | Valid IANA timezone identifier |
| `location_label` | string or null | No | Display label, maximum 120 characters |

The client should supply an IANA timezone from the device or from its manual-location lookup. The backend does not infer a timezone from coordinates in this first slice.

### Success response — 200

The response echoes the validated location fields:

```json
{
  "latitude": 18.5204,
  "longitude": 73.8567,
  "timezone": "Asia/Kolkata",
  "location_label": "Pune, Maharashtra, India"
}
```

### Validation errors — 422

FastAPI returns its standard validation error response when:
- latitude or longitude is outside its valid range;
- timezone is missing or is not a valid IANA identifier;
- a field has the wrong type or violates its length constraint.

## Explicitly out of scope

- Device geolocation and permission prompts (frontend responsibility).
- City search, geocoding and reverse geocoding.
- Inferring a timezone from coordinates.
- Sunrise/sunset, Panchang, festival or Hora calculations.
- Persisting a user's preferred location.

## Review needed

Backend and frontend should agree on:
1. Whether this request/response shape fits the chosen frontend.
2. Whether the frontend can provide an IANA timezone for both device and manually selected locations.
3. Whether the endpoint should remain a validation endpoint or become part of a later location profile API.

Do not integrate the frontend against this draft until the project lead and frontend owner approve it.
