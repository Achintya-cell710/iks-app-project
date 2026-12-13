# Gate 2 — Panchang API Contract v1

**Project:** KalaDrishti IKS App  
**Status:** Project-lead approved interface contract; calculation conventions remain pending  
**Branch:** `feature/gate2-panchang-api-contract`  
**Contract version:** `v1`  
**Scope:** Stable HTTP interface for frontend integration planning. This approval does not authorise authoritative Panchang calculations, production release, or Hora implementation.

## 1. Purpose and terminology

The backend owns Panchang calculations. The frontend must display returned values and must not calculate or infer Panchang limbs.

- **Current:** the limb active at the requested instant.
- **Udaya:** the limb present at the selected location's sunrise for the requested Panchang day.
- **Transitions:** boundary instants at which a limb changes.

Never label a value simply “Tithi” when its Current/Udaya meaning is not clear.

## 2. Approved endpoint

### `GET /api/v1/panchang`

Returns Panchang data for a local civil date, WGS84 location and IANA time zone.

| Query field | Type | Required | Rule |
|---|---|---:|---|
| `date` | `YYYY-MM-DD` | Yes | Local civil date being requested. |
| `latitude` | number | Yes | WGS84 decimal degrees, -90 through 90. |
| `longitude` | number | Yes | WGS84 decimal degrees, -180 through 180. |
| `timezone` | string | Yes | Valid IANA time-zone name, e.g. `Asia/Kolkata`. Never infer it from a city label. |
| `at` | ISO-8601 timestamp | No | Instant for Current values. If omitted, use the server's request-received instant, represented in the requested timezone. |
| `profile_id` | string | No | Explicit convention profile identifier. Omission must not silently select an unapproved profile. |

If `at` is supplied, it must identify an unambiguous instant. Validate its UTC offset against the supplied IANA timezone at that instant; reject mismatches rather than silently reinterpret them.

Use the existing backend naming `timezone` and `location_label`. Do not introduce `time_zone` or `label` aliases in v1.

### `GET /api/v1/panchang/conventions`

Returns available convention-profile metadata and each profile's status: `draft`, `approved`, or `deprecated`. This endpoint does not itself authorise a profile for calculation.

### Excluded

`GET /api/v1/hora` is not part of v1. Hora remains excluded until the project lead records a duration-model decision.

## 3. Approved success response shape

The following keys and nesting are the v1 interface. Nullable values are explicitly nullable; timestamps are ISO-8601 with an offset. Example values are illustrative, not calculation defaults.

```json
{
  "contract_version": "v1",
  "date": "2026-12-13",
  "timezone": "Asia/Kolkata",
  "location": {
    "latitude": 18.5204,
    "longitude": 73.8567,
    "location_label": "Pune, Maharashtra, India"
  },
  "convention": {
    "profile_id": null,
    "status": "unapproved",
    "ephemeris": null,
    "ayanamsha": null,
    "daily_assignment": null,
    "month_system": null
  },
  "solar_events": {
    "sunrise": null,
    "sunset": null,
    "next_sunrise": null,
    "source": null
  },
  "current": {
    "as_of": "2026-12-13T17:21:00+05:30",
    "tithi": null,
    "vara": null,
    "nakshatra": null,
    "yoga": null,
    "karana": null
  },
  "udaya": {
    "at": null,
    "tithi": null,
    "vara": null,
    "nakshatra": null,
    "yoga": null,
    "karana": null
  },
  "transitions": [],
  "warnings": []
}
```

### Limb object

For `tithi`, `nakshatra`, `yoga`, and `karana`, use this object shape when a value is available:

```json
{
  "index": 4,
  "name": "Chaturthi",
  "paksha": "Shukla",
  "starts_at": "2026-12-12T16:48:00+05:30",
  "ends_at": "2026-12-13T16:48:00+05:30",
  "is_active": true
}
```

- `paksha` is present for Tithi and null/omitted for other limbs.
- Karana must expose its traditional name and its 1–60 position through `index`; a half-Tithi position alone is insufficient.
- Vara is a weekday value object: `{"index": 0, "name": "Sunday"}`, using local civil weekday semantics for v1. This does not assert a festival or Panchang convention.
- A missing/unavailable calculation is represented by null only when the response also explains the limitation in `warnings`; do not fabricate placeholder astronomy.

### Transition object

Each item in `transitions` has: `limb` (one of `tithi`, `nakshatra`, `yoga`, `karana`), `from` (limb object or null), `to` (limb object or null), and `at` (ISO-8601 timestamp with offset). Return transitions relevant to the requested local Panchang date and its sunrise assignment; do not truncate a boundary that crosses midnight.

### Convention and warning objects

- `convention.status` is one of `draft`, `approved`, `deprecated`, `unapproved`.
- Convention provenance fields remain nullable until a project-approved profile supplies them.
- Each warning has `code`, `message`, and optional `details` object.
- `solar_events` timestamps are nullable if unavailable; `source` identifies the source/method when known.

## 4. Error response

All API errors use this envelope:

```json
{
  "error": {
    "code": "INVALID_TIME_ZONE",
    "message": "The supplied timezone is not a valid IANA timezone.",
    "details": {}
  }
}
```

Use these HTTP statuses consistently:

| HTTP status | Error codes |
|---|---|
| 400 | `INVALID_DATE`, `INVALID_COORDINATES`, `INVALID_TIME_ZONE`, `TIMESTAMP_ZONE_MISMATCH` |
| 404 | `UNKNOWN_PROFILE` |
| 409 | `CONVENTION_NOT_APPROVED` |
| 422 | `CALCULATION_OUT_OF_SUPPORTED_RANGE` |
| 503 | `SUNRISE_UNAVAILABLE`, `ASTRONOMY_PROVIDER_UNAVAILABLE` |

Do not return HTTP 200 with invented or demo values when a required calculation cannot be performed. FastAPI validation errors should be normalised into the same envelope before the endpoint is considered v1-conformant.

## 5. Required semantics and invariants

1. For one convention and one instant, each Current limb has exactly one active value.
2. Udaya values are evaluated at the selected location's actual local sunrise. A fixed 06:00 proxy is never sunrise.
3. Current and Udaya are independent response sections and must not be substituted for one another.
4. The IMD fixture for 13 December 2026 records Chaturthi ending at approximately 16:48 IST; at 17:21 Current is Panchami while Udaya remains Chaturthi.
5. Location affects solar events and sunrise-based assignment. Under a selected geocentric model, location does not shift the geocentric instant of a Tithi boundary.
6. All event instants include an explicit UTC offset. Preserve the requested civil date and source Panchang date where source notation crosses midnight.
7. Output precision must not exceed the selected calculation/reference precision.
8. No silent fallback to hard-coded demo values. Unavailable inputs, sunrise, provider, profile, or boundary must be represented by a typed error or warning.
9. Every calculated response identifies the convention profile/version and calculation source used.
10. Festival dates are out of scope; do not infer festivals from Tithi alone.
11. Hora is out of scope until separately approved.

## 6. Decisions deliberately not made by this contract

The following remain project/domain decisions and are not approved by freezing the HTTP interface:

- IMD baseline edition(s) and archived reference data.
- Reference station/city and regional validation fixtures.
- Ephemeris provider, reference frame, apparent/geocentric convention and supported date range.
- Ayanamsha.
- Regional calendar profile(s), month naming and language mapping.
- Daily display policy beyond the explicit Current/Udaya distinction.
- Festival scope.
- Hora duration model.

Until an approved calculation profile exists, the backend must not label calculated Panchang output authoritative. The frontend may build against the v1 response types and handle null/unavailable states, but must not replace demo values with fabricated API data.

## 7. Validation fixtures required before live calculation integration

- IMD 13 December 2026: Chaturthi ends about 16:48 IST; at 17:21 Current = Panchami and Udaya = Chaturthi.
- Resolve IMD `30:05` to 06:05 IST on 14 December while retaining 13 December as the source Panchang date.
- Tithi boundaries immediately before/after sunrise.
- Vriddhi and Kshaya sunrise assignment.
- Nakshatra/Pada transitions.
- Yoga wrap-around at 360 degrees.
- Karana positions 1, 2, 57, 58, 59, 60 and traditional name mapping.
- Same instant at two locations under the selected geocentric model.
- Amanta/Purnimanta month-label fixture after regional profile approval.

Expected values and tolerances must come from selected, archived sources; do not invent them.

## 8. Integration and release sequence

1. Backend implements the v1 request/response/error schema and contract tests.
2. Frontend may implement typed API-client and UI mapping against this frozen interface, including null/error states.
3. Live authoritative Panchang values remain blocked until the calculation profile, source fixtures, and astronomy provider pass review.
4. UI must keep Current and Udaya distinct.
5. Hora remains excluded until a separate decision.
6. No release approval is implied by this contract.

## 9. Approval record

**Project-lead decision:** The v1 endpoint direction, query field names, response nesting, limb/transition object shapes, and error envelope/status mapping are approved as the integration contract.

**Not approved:** astronomy provider, ephemeris/reference frame, ayanamsha, regional profile, authoritative calculations, festivals, Hora, production release.

**Next required reviews:** backend conformance tests and frontend confirmation that the v1 fields support the screens. Record any proposed breaking change as a new contract version; do not silently alter v1.
