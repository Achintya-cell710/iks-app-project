# Frontend Panchang integration — implementation note

**Status:** frontend adapter drafted; backend contract and endpoint are not yet approved or confirmed.

## What this change provides

- A small, isolated browser adapter at `js/panchang-api.js`.
- Request validation for date, coordinates, and IANA timezone.
- A timeout and explicit network, HTTP, invalid-JSON, and invalid-response errors.
- Independent `current` and `udaya` response properties. The adapter never fills one from the other.
- Preservation of sunrise, sunset, transitions, convention metadata, warnings, and the raw response.

## Deliberately not implemented here

This is not an astronomy engine. It does not calculate tithi, nakshatra, yoga, karana, sunrise, or Hora. It does not choose an ephemeris, ayanamsha, regional convention, or sunrise model.

The API draft in `docs/GATE2_PANCHANG_API_CONTRACT_DRAFT.md` must be reviewed and frozen by the project lead/backend owner before the adapter is connected to live screens. Confirm the exact response shape, endpoint base URL, error envelope, and authentication/CORS policy first.

## Expected request

`GET /api/v1/panchang?date=YYYY-MM-DD&lat=…&lon=…&timezone=Area%2FCity[&at=…][&profile_id=…]`

## Expected response fields

- `current`: limbs active at the requested instant (or the agreed default instant).
- `udaya`: limbs assigned at the selected local sunrise.
- `sunrise`, `sunset`: service-provided solar event data.
- `transitions`: event instants supplied by the service.
- `convention`: convention/provenance metadata.
- `warnings`: explicit limitations or data-quality notices.

Missing `current` or `udaya` remains missing. UI must show an unavailable state rather than display prototype values as live results.

## Integration checklist

1. Achintya confirms and approves the API contract and deployed route.
2. Add the script to the app entry point after the DOM and before the screen controller.
3. Call `KalaDrishtiPanchangApi.getPanchang({ date, latitude, longitude, timezone, at, profileId })`.
4. Render Current and Udaya from their own response objects and label each time basis.
5. Render loading, unavailable, and error states; never silently fall back to `pj()` prototype calculations.
6. Keep the existing prototype clearly labelled until production data is available.
7. Add integration tests against backend fixtures before enabling live data by default.

## Ownership

- UI/UX: screen states, labels, responsive presentation, and adapter integration.
- Backend/project lead (Achintya): calculation service, convention decisions, API implementation, and final schema approval.
- IKS research: source-backed definitions and validation fixtures.
