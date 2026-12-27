# Panchang v1 backend implementation foundation

**Branch:** `feature/panchang-v1-backend-foundation`
**Status:** implementation planning and contract alignment only
**Website baseline:** frozen; no website files are changed by this work.

## Frozen interface

The project-lead-approved Gate 2 v1 contract is the source of truth:
- `GET /api/v1/panchang`
- `GET /api/v1/panchang/conventions`
- Required request fields: `date`, `latitude`, `longitude`, `timezone`, `at`; optional `profile_id`.
- Sunrise-to-next-sunrise Panchang-day interval.
- Separate `current` and `udaya` objects.
- Standard `error` envelope and contract-defined status codes.
- Hora and festival calculations remain out of scope.

The existing frontend client at `js/panchang-api.js` is transport/response validation only. It does not calculate Panchang values.

## Implementation gates

### Gate A — API conformance
Implement Pydantic request/response models, query validation, timestamp-offset/timezone validation, consistent error handling, conventions endpoint and contract tests. The endpoint must return typed unavailable/provider errors until a calculation profile is approved. It must never return demo values as live data.

### Gate B — astronomy decision (blocking live calculations)
Project lead and IKS research must approve:
- ephemeris/provider and licence/redistribution terms;
- reference frame and geocentric/apparent conventions;
- ayanamsha;
- supported date range and precision;
- solar-event method and sunrise definition;
- archived reference fixtures and tolerances.

No provider, ayanamsha, or regional convention is selected by this implementation note.

### Gate C — calculation service
Only after Gate B: implement Sun/Moon longitudes, angular limb boundaries, transition instants, sunrise-based Udaya assignment, and provenance. Validate against archived trusted fixtures, including the approved IMD 13 Dec 2026 Current/Udaya case and midnight-crossing transitions.

### Gate D — frontend activation and prototype retirement
Only after Gate C passes tests and production endpoint deployment is verified:
1. wire the existing adapter to the production API;
2. preserve the existing website layout and visual baseline;
3. compare API responses against reference fixtures;
4. remove prototype calculations/labels from the live path;
5. retain an explicit unavailable state if the service fails — never silently fall back to prototype values;
6. publish the website only after acceptance.

## Non-negotiable safeguards

- Do not change `index.html`, CSS, assets, Utsav datasets, or APK workflow in this backend branch.
- Do not merge provisional calculations into `main`.
- Do not remove prototypes before the authoritative API is implemented, deployed, and validated.
- Do not implement Hora or derive festival dates from Tithi.
- Every response must identify its convention profile and calculation source.
