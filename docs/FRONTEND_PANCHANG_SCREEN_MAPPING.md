# Frontend screen mapping — Panchang API v1

**Owner:** Frontend implementation  
**Contract:** Gate 2 v1 on `feature/gate2-panchang-api-contract`  
**Scope:** Frontend presentation and API-client integration only.

## Contract alignment

The client uses the exact v1 request keys `date`, `latitude`, `longitude`, `timezone`, required `at`, and optional `profile_id`. It expects `contract_version`, `location`, `convention`, `solar_events`, `current`, `udaya`, `transitions`, and `warnings`. HTTP errors are read from `error.code`, `error.message`, and `error.details`.

No aliases such as `lat`, `lon`, `sunrise`, or `sunset` are used. Hora is not included.

## Screen mapping

| Screen | UI content | v1 source | Empty/unavailable behaviour |
|---|---|---|---|
| Today | Current Tithi | `current.tithi`; time basis `current.as_of` | Show “Current Tithi unavailable”; do not substitute Udaya or prototype result. |
| Today | Udaya Tithi | `udaya.tithi`; sunrise basis `udaya.at` | Show “Udaya Tithi unavailable”; do not substitute Current. |
| Today | Current Panchang limbs | `current.{tithi,vara,nakshatra,yoga,karana}` | Each missing limb gets its own unavailable state. |
| Today | Udaya Panchang limbs | `udaya.{tithi,vara,nakshatra,yoga,karana}` | Each missing limb gets its own unavailable state. |
| Today | Location/date context | `location.location_label`, `location.latitude`, `location.longitude`, `date`, `timezone` | Keep coordinates/timezone explicit; do not infer timezone from city label. |
| Today / Calendar | Convention status | `convention.status`, `convention.profile_id`, provenance fields | If status is not `approved`, show “Convention not approved — values are provisional”, not an authoritative badge. |
| Today / Calendar | Sunrise/sunset | `solar_events.sunrise`, `solar_events.sunset`, `solar_events.source` | Show unavailable; never insert a fixed 06:00 sunrise. |
| Calendar | Selected-date Current and Udaya | Same separate `current` and `udaya` objects for selected local date | Maintain two labelled groups; never collapse to one “Tithi”. |
| Details | Limb end/start times | Limb `starts_at` and `ends_at`; `transitions[].at` | Render supplied timestamps with offsets; no client-side boundary calculation. |
| Any Panchang view | Warnings | `warnings[]` | Display service warnings with their code/message. |

## Shared UI states

1. **Idle:** date/location controls available; no implied live result.
2. **Loading:** skeletons or “Loading Panchang…” for the requested date/location.
3. **Success, approved profile:** render returned values and convention provenance.
4. **Success, unapproved profile:** render only if the product owner explicitly wants provisional output; persistent provisional label is mandatory.
5. **Partial/unavailable limb:** render “Unavailable” for that field; retain other returned fields.
6. **Request error:** map HTTP error envelope to a concise message and retry action. In particular, 409 `CONVENTION_NOT_APPROVED` must not trigger a fallback calculation.
7. **Network/timeout/invalid response:** retain selected date/location and offer retry; never silently show prototype values as API data.

## Current vs Udaya presentation rules

- Use the visible labels **Current Tithi** and **Udaya Tithi**.
- Current is tied to `current.as_of`; Udaya is tied to `udaya.at` (the backend-selected sunrise instant).
- Do not imply Udaya means the current instant.
- Do not infer a missing value from another section.
- Keep the existing simplified prototype calculation visibly marked as demo until the live integration is approved. It must not be blended with API values.
- The client does not calculate Panchang limbs, sunrise, transitions, or Hora.

## Release boundary

The frozen interface authorises client integration planning, not authoritative astronomy or production release. The calculation profile, provider, ephemeris/reference frame, ayanamsha, regional conventions, and production release remain separate approval gates. Hora remains out of scope.
