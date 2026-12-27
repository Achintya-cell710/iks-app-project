# Panchang preview API integration contract

## Endpoint

`GET /api/v1/panchang/preview`

This endpoint is **non-production only** and is disabled by default. It requires both:

- `PANCHANG_PREVIEW_ENABLED=true`
- A configured astronomy provider with a locally provisioned ephemeris file whose SHA-256 matches the trusted configured digest.

It accepts `date`, `latitude`, `longitude`, `timezone` (IANA name), `at` (ISO-8601 timestamp with offset matching that timezone), and `ayanamsha_deg` (explicit numeric test offset).

Example (only after explicitly enabling preview and configuring a trusted test provider):

```http
GET /api/v1/panchang/preview?date=2027-01-01&latitude=18.52&longitude=73.85&timezone=Asia%2FKolkata&at=2027-01-01T17%3A30%3A00%2B05%3A30&ayanamsha_deg=24
```

## Response

The versioned response contains current Tithi, Karana, Nakshatra, Yoga and Vara indices/names; Udaya Tithi; sunrise/sunset/next sunrise; and next transition instants for Tithi, Karana, Nakshatra and Yoga. Transition instants are UTC ISO-8601 strings ending in `Z`.

Every response is labelled `preview_only_unapproved` and includes warnings that the explicit constant ayanamsha offset is only for integration testing. Do not display this endpoint as an authoritative Panchang or use it to determine religious observances.

## Production endpoint

`GET /api/v1/panchang` remains fail-closed until a convention profile is formally approved and independent ephemeris validation is complete. The preview flag does not change that gate.

## Frontend integration guidance

- Keep the current website data source and presentation unchanged until the production API is approved.
- A future API client should use the typed v1 schema, pass the user's selected coordinates and IANA timezone, and handle 400/404/409/503 responses explicitly.
- Never fall back from an API error to preview values or another location's Panchang.
