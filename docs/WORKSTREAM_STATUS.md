# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-13

## Overall status

**Current phase:** Backend foundation and pure-function calculation test suite verified (26 tests passed). Member 4's revised Panchang and Hora research draft is submitted in a research-only branch for review. Gate 1 is not accepted; project-lead decisions remain pending.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Original suite: **18 tests passed**. Swagger: `GET /` and `GET /api/v1/health` both returned HTTP 200. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | User pulled the corrected Yoga wrap-around test and confirmed **26 tests passed**. Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements (Member 4) | `research/iks-gate1-revision` | **Revised research draft — review pending** | Separate research-only handoff includes five-limb Panchang, Tithi notes and Hora specification. IMD 2026–27 daily example now identifies edition, adopted Central Station and >24h notation. Hora duration and baseline product conventions remain pending project-lead decisions. No Gate 1 acceptance. |
| UI/UX (Member 3) | `feature/uiux-...` (create when started) | **Visual exploration authorised** | Project lead supplied `kaladrishti.html` design reference; `design/REFERENCE_DESIGN.md` records the visual language, screens and prototype limitations. Member 3 may start visual audit/wireframes now; final sign-off still depends on IKS content review, API contract alignment and explicit approval. |
| Frontend | `feature/frontend-...` (create when started) | Not started | Wait for approved UI/UX handoff and API contract before dependent implementation/integration. |
| Integration | `feature/integration-...` (create when needed) | Blocked | Requires an implemented frontend feature and matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; do not use for in-progress development.
- Backend working branch: `feature/backend-setup`.
- Member 4 research-only review branch: `research/iks-gate1-revision`; excludes `index.html` UI changes.
- Backend: Python + FastAPI; SQLite/PostgreSQL choice and database layer to be implemented when required.
- Frontend framework and web/mobile packaging remain to be confirmed by the team.
- The uploaded `kaladrishti.html` is the desired visual reference direction; see `design/REFERENCE_DESIGN.md`. The visual design still requires formal UI/UX refinement and approval.
- The product name is shown as KalaDrishti in the visual reference; confirm before treating it as a final naming decision.

## Immediate next action

**Member 4 starts Gate 1.** Prepare the Panchang/IKS research specification: definitions and terminology, regional/tradition variations, candidate calculation conventions (ayanamsha and sidereal frame), sunrise/time-zone/location assumptions, candidate ephemerides and licence information to be checked by the backend lead, authoritative source references, and sample reference cases. Submit the written findings for user/team review. Do not start production date/location calculations, final UI designs or frontend integration until the relevant gates are approved.

## Gate acceptance log

| Gate | Acceptance evidence | Status |
|---|---|---|
| Repository setup | Clone, feature branch checkout, virtual environment and dependencies ready | Passed |
| Backend foundation | Original local suite: 18 passed; Swagger root and health both HTTP 200 | Passed |
| Pure Panchang calculation suite | User confirmed corrected expanded Pytest output: **26 passed** | Passed |
| Panchang conventions and IKS requirements | Revised research-only PR, reference evidence, resolved open conventions and explicit user/team approval | Revised draft submitted; review pending |
| UI/UX visual exploration | Reference reviewed; design brief recorded; Member 3 starts exploration and wireframes | Ready to start / In progress |
| Backend/API contract | Versioned schemas/examples and frontend agreement | Pending |
| Frontend implementation | Approved design + API contract consumed, local checks passed | Pending |
| End-to-end integration | Integrated test evidence and explicit user/team approval | Pending |
| Release readiness | Clean setup, reviewed changes, known limitations and approval | Pending |


## Member 4 research revision — 2026-12-13 (review response)

- Created a research-only branch `research/iks-gate1-revision` from `main`; this submission excludes `index.html` and other UI implementation changes.
- Kept Hora duration explicitly undecided. Neither the 12+12 model nor the one-twenty-fourth Ahoratra description is an approved KalaDrishti convention.
- Tightened the IMD validation citation to the *Rashtriya Panchang* 1948 Saka Era (2026–27 A.D.) daily entry for 13 December 2026, identifying the adopted Central Station (82°30′ E, 23°11′ N) and IST time basis.
- Documented IMD's beyond-midnight notation: 30:05 means 06:05 IST on the following Gregorian civil date, while remaining within the preceding sunrise-based Panchang entry.
- Reference edition/year, baseline station/city, sunrise-versus-current display, sidereal convention/ayanamsha, regional profile and festival scope remain open project decisions. No Gate 1 acceptance or implementation approval is implied.
