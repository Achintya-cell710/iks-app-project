# Gate 2 — Panchang API Contract Draft

**Project:** KalaDrishti IKS App  
**Status:** Draft for project-lead, backend and frontend review  
**Branch:** `feature/gate2-panchang-api-contract`  
**Contract version:** `v1` (proposed; not yet approved)  
**Research basis:** Gate 1 handoff in `research/iks-gate1-revision`, especially `PANCHANG_SPECIFICATION.md`, `notes/TITHI.md`, and the dated IMD fixture.  
**Scope:** Contract and sequencing only. This document does not select an ephemeris, ayanamsha, sunrise algorithm, regional calendar profile, or Hora duration model.

## 1. Gate 2 objective

Define a stable boundary between the UI and backend so that the UI does not calculate Panchang values or infer calendar conventions. The backend must be able to distinguish:

- **Current**: the limb active at a requested instant.
- **Udaya**: the limb present at the selected location's sunrise for the Panchang day.
- **Transitions**: the astronomical event instants at which a limb changes.

These are different views of the same underlying sequence. A value must never be labelled simply “Tithi” if the contract cannot say whether it is current or sunrise-assigned.

## 2. Proposed endpoints

### 2.1 GET `/api/v1/panchang`

Returns Panchang data for a requested local civil date, location and time zone.

Proposed query fields:

| Field | Type | Required | Meaning |
|---|---|---:|---|
| `date` | `YYYY-MM-DD` | Yes | Local civil date being viewed. |
| `latitude` | decimal degrees | Yes | WGS84 latitude, -90 to 90. |
| `longitude` | decimal degrees | Yes | WGS84 longitude, -180 to 180. |
| `time_zone` | IANA name | Yes | e.g. `Asia/Kolkata`; must not be inferred from a city label. |
| `at` | ISO-8601 timestamp | No | Instant for Current values; if omitted, server uses a documented request-time policy. |
| `profile_id` | string | No | Explicit, versioned calendar convention profile. No implicit profile until approved. |

If `at` is supplied, its offset/instant must be validated against `time_zone`. The API must not silently reinterpret a timestamp from a different zone.

### 2.2 GET `/api/v1/panchang/conventions`

Returns the supported convention profiles and their status (e.g. `draft`, `approved`, `deprecated`). Until a profile is approved, the endpoint may expose draft metadata but the calculation endpoint must not claim authoritative results.

### 2.3 Future endpoint — not in Gate 2 MVP

`GET /api/v1/hora` is deliberately excluded from implementation until the project decides the Hora duration convention. Hora is supplementary and not one of the five Panchang limbs.

## 3. Proposed response shape

The following is illustrative JSON, not a frozen schema:

```json
{
  "contract_version": "v1",
  "date": "2026-12-13",
  "time_zone": "Asia/Kolkata",
  "location": {
    "latitude": 18.5204,
    "longitude": 73.8567,
    "label": "Pune, Maharashtra, IN"
  },
  "convention": {
    "profile_id": "pending",
    "status": "unapproved",
    "ephemeris": "pending",
    "ayanamsha": "pending",
    "daily_assignment": "pending",
    "month_system": "pending"
  },
  "solar_events": {
    "sunrise": null,
    "sunset": null,
    "next_sunrise": null,
    "source": "pending"
  },
  "current": {
    "as_of": null,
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

Each limb value should use a common object shape:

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

Fields are illustrative. The exact names, nullability, timestamp precision and enum vocabulary require backend/frontend agreement before the schema is frozen. `paksha` applies to Tithi only. Karana should expose both its 1–60 position and the traditional name; the research says a half-Tithi position alone is not a complete Karana implementation.

## 4. Semantics and invariants

1. **One instant, one current value:** for a given convention and instant, each current limb has one active value.
2. **Udaya is explicit:** Udaya values are evaluated at the selected local sunrise; never substitute a fixed 06:00 proxy and call it sunrise.
3. **Current is instant-based:** a request at 17:21 IST on 13 December 2026 must not return Chaturthi as Current when the IMD fixture says Chaturthi ended around 16:48; Panchami is Current while Chaturthi remains Udaya for that sunrise day.
4. **Location affects solar events and Udaya assignment:** location does not shift the geocentric instant of a Tithi boundary in the selected reference model.
5. **Timezone is explicit:** all event instants are returned as ISO-8601 timestamps with offset; retain source Panchang date separately when a source uses sunrise-day notation beyond midnight.
6. **No false precision:** output precision must not exceed the selected calculation/reference precision.
7. **No silent fallback:** if location, sunrise, ephemeris, profile or a boundary cannot be resolved, return a typed warning/error; do not use hard-coded demo values.
8. **Convention provenance:** every calculated response identifies the profile/version and calculation source used.
9. **Festival dates are out of scope:** do not infer festivals from Tithi alone.
10. **Hora is out of scope until separately approved:** do not expose demo equal slots as real Hora calculations.

## 5. Proposed error model

Use a consistent FastAPI error envelope (exact implementation to be agreed):

```json
{
  "error": {
    "code": "CONVENTION_NOT_APPROVED",
    "message": "No approved Panchang convention profile is configured.",
    "details": {}
  }
}
```

Proposed codes include:

- `INVALID_DATE`
- `INVALID_COORDINATES`
- `INVALID_TIME_ZONE`
- `TIMESTAMP_ZONE_MISMATCH`
- `UNKNOWN_PROFILE`
- `CONVENTION_NOT_APPROVED`
- `SUNRISE_UNAVAILABLE`
- `ASTRONOMY_PROVIDER_UNAVAILABLE`
- `CALCULATION_OUT_OF_SUPPORTED_RANGE`

## 6. Required domain decisions before authoritative calculation

These remain open from Gate 1 and must be decided explicitly:

| Decision | Research handoff says | Gate 2 requirement |
|---|---|---|
| IMD reference edition/year | 1948 Saka / 2026–27 is a dated example, not permanent baseline | Select baseline edition(s) and archive exact reference data. |
| Reference station/city | IMD fixture uses adopted Central Station, not Pune/Mumbai | Choose national reference station and regional fixtures; don't mix solar data across stations. |
| Daily display | Sunrise label and current instant are distinct | Approve UI labels and whether both are shown. |
| Ephemeris/reference frame | Not selected | Choose provider/library, coordinate frame, apparent/geocentric convention and supported date range. |
| Ayanamsha | Not selected | Choose sidereal zero point for Nakshatra/Yoga and related outputs. |
| Regional profile | Maharashtra uses Amanta; app regional UX needs explicit profile | Decide MVP profile(s), month naming and language mapping. |
| Festival scope | Festival rules require separate research | Explicitly include or exclude festivals from MVP. |
| Hora duration | Two non-equivalent descriptions; neither approved | Keep out of calculation API until decision is recorded. |

## 7. Validation contract

The backend must include fixtures/tests before UI integration:

- IMD 13 December 2026: Chaturthi ending about 16:48 IST; at 17:21 Current = Panchami, Udaya = Chaturthi.
- Verify the fixture's 30:05 notation resolves to 06:05 IST on 14 December while retaining 13 December as the source Panchang date.
- Tithi boundaries immediately before/after sunrise.
- Vriddhi and Kshaya sunrise assignment.
- Nakshatra and Pada boundary transitions.
- Yoga wrap-around at 360°.
- Karana positions 1, 2, 57, 58, 59, 60 and traditional name mapping.
- Same instant at two locations: astronomical event instant remains consistent under the selected geocentric model; sunrise/Udaya assignment may differ.
- Amanta/Purnimanta month-label fixture for a Krishna Paksha date after regional profile approval.

Expected values must be copied from the selected, archived source edition and station. Do not invent timestamps or tolerances.

## 8. Implementation sequence

1. **Contract review:** backend + frontend agree request/response/error schemas and labels.
2. **Decision record:** project lead/domain reviewer approve reference edition, station, display basis, ephemeris/ayanamsha and regional profile. Hora remains separate.
3. **Astronomy adapter spike:** compare candidate providers against the approved fixtures; record precision, licensing, supported range and timezone/sunrise behavior before selection.
4. **Pure domain layer:** implement five limbs and Karana name mapping using injected astronomical positions; no HTTP or UI concerns.
5. **Location/day service:** resolve local solar events and assemble Current/Udaya/transition values.
6. **API layer:** expose versioned endpoint with provenance and typed errors.
7. **Contract tests:** test schemas, edge cases and the IMD regression fixture.
8. **Frontend integration:** replace demo data only after the endpoint and conventions pass review.
9. **Release gate:** compare mobile/desktop UI against backend responses; no merge until evidence and approvals are recorded.

## 9. Out of scope for this draft

- Selecting or installing an ephemeris library.
- Declaring an ayanamsha or regional convention.
- Choosing a Hora model or implementing Hora endpoints.
- Festival determination.
- Database persistence/caching policy.
- Replacing prototype UI values before calculation validation.

## 10. Approval checklist

- [ ] Backend lead approves request/response shape.
- [ ] Frontend lead approves field names and Current/Udaya presentation.
- [ ] Project lead approves the domain decisions in Section 6 or records explicit deferred scope.
- [ ] Domain reviewer confirms the reference fixtures and calculation tolerances.
- [ ] Hora remains excluded until its duration model is separately decided.

**Status:** Draft only. No authoritative calculation defaults are approved by this document.
