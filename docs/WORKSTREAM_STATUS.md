# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-19

## Overall status

**Current phase:** Gate 1 research handoff for Member 4 has been explicitly approved by the project lead on 2026-12-13. The revised research package is accepted as the domain-research baseline. This does not approve unresolved astronomical/product conventions, production calculations, UI/UX, the API contract, or downstream integration. PR #4 remains open, in draft and unmerged by project-lead instruction.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Existing pure-calculation baseline: **26 tests passed** (user-reported). |
| Location foundation | `feature/backend-location-foundation` | Locally verified | Location schema, `POST /api/v1/location/validate`, four validation tests and draft API contract are present. User pulled the branch and confirmed **30 tests passed**; Swagger endpoint returned HTTP 200. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements (Member 4) | `research/iks-gate1-revision` | **Gate 1 approved — research handoff** | Project lead approved the revised research package on 2026-12-13. PR #4 remains open, draft and unmerged. Hora duration and other conventions remain separate project decisions. |
| UI/UX (Member 3) | `feature/uiux-regional-dates-nakshatra` | Prototype revised; PR #3 review pending | Revised six-tab prototype and handoff are in PR #3. Actual phone/tablet responsive verification remains outstanding; no final UI/UX sign-off is claimed. |
| Frontend (Member 2) | `feature/frontend-foundation` | Integration PR #12 open for review | React screens and API client are implemented; tests and build pass. PR is based on the location-foundation branch. Requests remain blocked until the backend supplies an approved sunrise-day date resolver; no fallback Panchang values are used. |
| Integration | To be created when needed | Blocked | Requires implemented frontend features and an approved matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; use feature branches for in-progress development.
- Backend: Python + FastAPI.
- Location validation accepts latitude, longitude, IANA timezone and optional `location_label`; it does not geocode, calculate sunrise/sunset, calculate Panchang/Hora or persist preferences.
- The HTML prototype is a design reference, not a source of production astronomical values.
- Product calendar direction: Indian National/Shaka calendar only; Marathi in Maharashtra and Hindi outside Maharashtra.
- Main app areas: Today, Sky, Calendar, Grahas, Eras and Learn. Hora is an additional feature within Today initially, with a 24-period detail timetable.
- Hora production intervals must be location-aware and based on local sunrise/sunset; fixed 60-minute periods are not an approved production rule.

## Open project decisions — do not invent defaults

- Permanent reference edition/year and baseline station/city.
- Sidereal reference frame and ayanamsha.
- Daily display behavior for Current Tithi and Udaya Tithi (research supports distinguishing and clearly labelling both; final product behavior remains to be confirmed).
- Hora duration convention: Model A (12 equal daylight + 12 equal nighttime intervals) versus Model B (24 equal intervals across a complete Ahoratra). **Neither model is approved.**
- Regional profile details and festival scope.

## Immediate next actions

1. **Project lead / backend:** begin Gate 2 planning and prepare the versioned API contract, keeping all unresolved domain choices explicit.
2. **Member 3 (UI/UX):** complete real-device responsive verification and submit the final handoff for review.
3. **Member 2 (frontend):** keep PR #12 open for review. Coordinate the sunrise-day date resolution with the backend owner before enabling Today API requests.
4. **Member 4 (research):** Gate 1 research handoff is accepted; provide clarification if requested. No further revision is required for the accepted scope.
5. Keep PR #4 open, draft and unmerged. Gate 1 approval is not merge authorization.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Existing backend foundation | User-reported baseline test suite passed; root and health Swagger checks returned HTTP 200 | Passed |
| Existing pure Panchang calculation suite | User confirmed expanded Pytest output: **26 passed** | Passed |
| Location foundation | User pulled branch, ran expanded Pytest suite (**30 passed**) and checked Swagger location endpoint (HTTP 200) | Verified by user |
| Panchang conventions and IKS requirements (Gate 1) | Revised research-only PR #4, cited source corrections, IMD fixture and explicit project-lead approval on 2026-12-13. Acceptance is for the research handoff only. | **Approved — research handoff only** |
| UI/UX handoff | Approved flows, responsive screens, component states and explicit project-lead approval | Pending |
| Backend/API contract | Versioned schemas/examples, frontend agreement and explicit project-lead approval | Draft added; review pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | PR #12 open; five frontend tests and production build pass; sunrise-day date resolution remains blocked |
| End-to-end integration | Integrated test evidence and explicit project-lead approval | Pending |
| Release readiness | Clean setup, reviewed pull requests, known limitations and approval | Pending |

## Gate 1 decision record — 2026-12-13

- Member: **Member 4 — IKS research (Ziyan)**.
- Decision: **Approved by project lead**.
- Scope: acceptance of the revised Panchang/Hora research handoff as the project's research baseline.
- PR: [#4 — IKS research handoff](https://github.com/Achintya-cell710/iks-app-project/pull/4) remains **open, draft and unmerged**.
- Explicit exclusions: this approval does not select a Hora duration model, settle the remaining astronomical/product conventions, approve production calculation implementation, approve UI/UX, or approve the API contract.
- Next phase: Gate 2 planning and versioned API contract work, with unresolved choices documented rather than silently defaulted.
