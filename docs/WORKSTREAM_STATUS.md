# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-14

## Overall status

**Current phase:** The backend foundation and pure calculation suite have user-reported verification (26 tests passed). The location-foundation branch contains coordinate/timezone validation and a draft API contract; local verification and acceptance are pending. The React frontend has a local build-verified design prototype with illustrative content. UI/UX handoff, API contract and IKS research review remain pending before production data and integration.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Existing baseline: **26 tests passed** (user-reported). |
| Location foundation | `feature/backend-location-foundation` | **Added — verification pending** | Added a Pydantic location model, `POST /api/v1/location/validate`, four API validation tests, and `docs/API_CONTRACT_DRAFT.md`. No local test run or frontend agreement has been reported yet. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements (Member 4) | Research/specification workstream | **Research/review pending** | Need documented Panchang and Hora definitions, regional assumptions, sources, calculation convention options and trusted reference cases. Await user/team review and approval before production calculation work. |
| UI/UX (Member 3) | `feature/uiux-...` | Prototype submitted; handoff pending | HTML prototype is present at `index.html` on `feature/backend-setup`. Hora and location UI refinements are being explored; final handoff still requires review and explicit approval. |
| Frontend | `feature/frontend-foundation` | React screen port complete; API integration in progress | Today now requests the frozen Panchang v1 endpoint and maps Current/Udaya separately with loading, error, unavailable and 409 states. Explicit location timezone configuration is required because saved locations currently contain coordinates but no IANA timezone. API contract branch is not merged into this frontend checkout. |
| Integration | `feature/integration-...` | Blocked | Requires an implemented frontend feature and approved matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; do not use for in-progress development.
- Existing backend baseline branch: `feature/backend-setup`.
- Current location-foundation branch: `feature/backend-location-foundation`.
- Backend: Python + FastAPI; SQLite/PostgreSQL choice and database layer to be implemented when required.
- Frontend platform selected by the project lead on 2026-12-13: React web, using Vite.
- The HTML prototype is a design reference, not a source of production astronomical values.
- Location input is initially supplied by the client: latitude, longitude, IANA timezone and optional display label. The backend validates these values; it does not yet geocode, infer timezone, persist preferences, or calculate sunrise/sunset.
- Hora is being considered as an additional feature; traditional rules and calculation conventions must be documented and approved before production implementation.

## Immediate next actions

1. Pull `feature/backend-location-foundation` and run the backend test suite locally. Record the actual output; do not mark the new code verified until then.
2. Review all six screens in the local preview with the group and note any requested frontend changes.
3. Continue Member 4's Gate 1 research and review the resulting Panchang/Hora specification before implementing production astronomical calculations.
4. Continue UI/UX refinement for Hora and location states; frontend integration remains gated on approved design and API contract.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Existing backend foundation | User-reported baseline test suite passed; root and health Swagger checks returned HTTP 200 | Passed |
| Existing pure Panchang calculation suite | User confirmed corrected expanded Pytest output: **26 passed** | Passed |
| Location foundation | New branch code pulled, expanded Pytest suite run locally, and Swagger request checked | Added; verification pending |
| Panchang/Hora conventions and IKS requirements | Written research specification, trusted reference cases and explicit user/team approval | Pending |
| UI/UX handoff | Approved flows, responsive screens, component states and explicit project lead approval | Pending |
| Backend/API contract | Versioned schemas/examples and frontend agreement, followed by project lead approval | Draft added; review pending |
| Frontend foundation | React web scaffold, local build result, and project lead review | Build verified; review pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | React navigation and all six screens ported; dialogs remain reused and API integration is pending |
| End-to-end integration | Integrated test evidence and explicit user/team approval | Pending |
| Release readiness | Clean setup, reviewed pull requests, known limitations and approval | Pending |
