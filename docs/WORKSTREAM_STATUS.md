# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-13

## Overall status

**Current phase:** Backend foundation and pure-function calculation test suite verified (26 tests passed). Member 4's five-limb Panchang specification has been revised with regional-calendar clarifications and source validation examples; a separate Hora research specification has also been added. Both are awaiting project-lead / lead-developer review. Gate 1 is not yet accepted.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Original suite: **18 tests passed**. Swagger: `GET /` and `GET /api/v1/health` both returned HTTP 200. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | User pulled the corrected Yoga wrap-around test and confirmed **26 tests passed**. Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements (Member 4) | `feature/backend-setup` | **Revised draft added — awaiting review** | Updated `research/panchang/PANCHANG_SPECIFICATION.md` with exact Amanta/Purnimanta and Maharashtra Marathi-calendar context, reference-based validation examples and page details. Added separate `research/panchang/HORA_SPECIFICATION.md` covering planetary sequence, weekday lord, sunrise/sunset anchoring, variable-duration model, source differences and worked examples. Tithi note remains at `research/panchang/notes/TITHI.md`. No user/team acceptance yet. |
| UI/UX (Member 3) | `feature/uiux-...` (create when started) | **Visual exploration authorised** | Project lead supplied `kaladrishti.html` design reference; `design/REFERENCE_DESIGN.md` records the visual language, screens and prototype limitations. Member 3 may start visual audit/wireframes now; final sign-off still depends on IKS content review, API contract alignment and explicit approval. |
| Frontend | `feature/frontend-...` (create when started) | Not started | Wait for approved UI/UX handoff and API contract before dependent implementation/integration. |
| Integration | `feature/integration-...` (create when needed) | Blocked | Requires an implemented frontend feature and matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; do not use for in-progress development.
- Current working branch: `feature/backend-setup`.
- Backend: Python + FastAPI; SQLite/PostgreSQL choice and database layer to be implemented when required.
- Frontend framework and web/mobile packaging remain to be confirmed by the team.
- The uploaded `kaladrishti.html` is the desired visual reference direction; see `design/REFERENCE_DESIGN.md`. The visual design still requires formal UI/UX refinement and approval.
- The product name is shown as KalaDrishti in the visual reference; confirm before treating it as a final naming decision.

## Immediate next action

**Project lead / lead developer reviews the revised IKS research handoff and draft PR #2.** Review `research/panchang/PANCHANG_SPECIFICATION.md` and `research/panchang/HORA_SPECIFICATION.md`. Resolve the Hora duration model, reference edition/city, sunrise-vs-current-time display, sidereal convention/ayanamsha, Marathi Amanta calendar profile, and festival scope. Select reproducible dated reference cases and record exact expected values before approving Gate 1. Do not treat research notes as final technical decisions until the conventions are agreed.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Backend foundation | Original local suite: 18 passed; Swagger root and health both HTTP 200 | Passed |
| Pure Panchang calculation suite | User confirmed corrected expanded Pytest output: **26 passed** | Passed |
| Panchang conventions and IKS requirements | Revised five-limb and Hora research, source/page details, reference cases and explicit user/team approval | Revised draft added; review pending |
| UI/UX visual exploration | Reference reviewed; design brief recorded; Member 3 starts exploration and wireframes | Ready to start / In progress |
| Backend/API contract | Versioned schemas/examples and frontend agreement | Pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | Pending |
| End-to-end integration | Integrated test evidence and explicit user/team approval | Pending |
| Release readiness | Clean setup, reviewed changes, known limitations and approval | Pending |


## Member 4 research revision — 2026-12-13

- Added `research/panchang/HORA_SPECIFICATION.md` as a separate supplementary Hora research document. It distinguishes the 12-day/12-night variable-duration method from other textual descriptions and leaves the convention for team approval.
- Revised `research/panchang/PANCHANG_SPECIFICATION.md` with explicit Amanta/Purnimanta month reckoning, Maharashtra's Amanta Marathi-calendar context, source/page details and dated reference examples from IMD and a Marathi calendar.
- Updated the open review request in GitHub PR #2. The PR remains a draft and must not be merged until the project lead approves the research and the required gates.
- These are added research artifacts only. No new code, technical architecture choice, local verification claim or Gate 1 acceptance is implied.
