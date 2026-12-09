# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-09

## Overall status

**Current phase:** Backend foundation and pure-function calculation test suite verified. Production Panchang conventions, ephemeris/date-location calculations, UI/UX and frontend workstreams remain pending.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Original suite: **18 tests passed**. Swagger: `GET /` and `GET /api/v1/health` both returned HTTP 200. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | User pulled the corrected Yoga wrap-around test and confirmed **26 tests passed**. Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements | To be agreed | Not started as a formal gate | Calculation conventions and trusted comparison cases still need team review and approval. |
| UI/UX | `feature/uiux-...` (create when started) | Not started | Must read project context/workflow and agree requirements before design sign-off. |
| Frontend | `feature/frontend-...` (create when started) | Not started | Wait for approved UI/UX handoff and API contract before dependent implementation/integration. |
| Integration | `feature/integration-...` (create when needed) | Blocked | Requires an implemented frontend feature and matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; do not use for in-progress development.
- Current working branch: `feature/backend-setup`.
- Backend: Python + FastAPI; SQLite/PostgreSQL choice and database layer to be implemented when required.
- Frontend framework and web/mobile packaging remain to be confirmed by the team.
- The final app name is not yet confirmed; `Kaladrishti` is only a proposal.

## Immediate next action

The pure calculation test gate is passed. Next, prepare and review the Panchang calculation specification with the team: ephemeris choice/licence, ayanamsha, sidereal longitude convention, location and time-zone handling, sunrise definition, regional rules and trusted reference test cases. Do not implement production date/location calculations until these choices are explicitly approved.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Backend foundation | Original local suite: 18 passed; Swagger root and health both HTTP 200 | Passed |
| Pure Panchang calculation suite | User confirmed corrected expanded Pytest output: **26 passed** | Passed |
| Panchang conventions and IKS requirements | Written calculation specification, trusted reference cases and explicit user/team approval | Pending |
| UI/UX handoff | Approved flows, wireframes, visual system and responsive states | Pending |
| Backend/API contract | Versioned schemas/examples and frontend agreement | Pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | Pending |
| End-to-end integration | Integrated test evidence and explicit user/team approval | Pending |
| Release readiness | Clean setup, reviewed changes, known limitations and approval | Pending |
