# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-09

## Overall status

**Current phase:** Backend foundation verified; foundational Panchang calculation modules in progress. UI/UX and frontend workstreams have not started.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Original suite: **18 tests passed**. Swagger: `GET /` and `GET /api/v1/health` both returned HTTP 200. |
| Panchang calculations | `feature/backend-setup` | Awaiting local verification | Tithi/Nakshatra were included in the 18 passing tests. Yoga/Karana modules and tests have since been added; user still needs to pull latest commits and run expanded suite. |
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

1. User pulls the latest `feature/backend-setup` commit `45872d4` (the Yoga wrap-around test uses a value safely inside the target segment).
2. User runs `python -m pytest` from the `backend/` directory.
3. User shares the result. Keep this gate pending until the corrected suite passes; only then proceed to the next calculation/ephemeris gate.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Backend foundation | Original local suite: 18 passed; Swagger root and health both HTTP 200 | Passed |
| Yoga/Karana expanded suite | Latest branch pulled and expanded Pytest output reviewed | Pending |
| Product/IKS requirements | Written requirements and explicit user/team approval | Pending |
| UI/UX handoff | Approved flows, wireframes, visual system and responsive states | Pending |
| Backend/API contract | Versioned schemas/examples and frontend agreement | Pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | Pending |
| End-to-end integration | Integrated test evidence and explicit user/team approval | Pending |
| Release readiness | Clean setup, reviewed changes, known limitations and approval | Pending |
