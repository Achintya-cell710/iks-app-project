# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file only when repository state or verification evidence changes.
>
> Last updated: 2026-12-13 (PR #4 review follow-up)

## Overall status

**Current phase:** Backend foundation and pure-function calculation test suite verified (26 tests passed). Member 4's updated Panchang and Hora research draft is maintained on the research-only branch and in PR #4 for another review. Gate 1 is not accepted; project-lead decisions remain pending.

| Workstream | Branch | Status | Latest evidence / blocker |
|---|---|---|---|
| Backend foundation | `feature/backend-setup` | Locally verified | Original suite: **18 tests passed**. Swagger: `GET /` and `GET /api/v1/health` both returned HTTP 200. |
| Panchang pure calculations | `feature/backend-setup` | Locally verified | User pulled the corrected Yoga wrap-around test and confirmed **26 tests passed**. Tithi, Nakshatra, Yoga and half-Tithi position (Karana index) have unit-tested pure functions. Astronomical positions, traditional Karana name mapping and date/location Panchang service remain unimplemented. |
| IKS research / requirements (Member 4) | `research/iks-gate1-revision` | **Revised research draft — review pending** | PR #4 (open, draft) contains the research-only specifications and notes plus a dated-provenance IMD transcription fixture; UI implementation is excluded. Branch metadata is aligned across the research docs, Tithi references now include printed page/section details and completed verification notes, and the Hora duration comparison distinguishes the two models. Hora duration and baseline product conventions remain pending project-lead decisions. No Gate 1 acceptance. |
| UI/UX (Member 3) | `feature/uiux-regional-dates-nakshatra` | **Prototype revised — PR review pending** | PR #3 (open, non-draft, unmerged) contains the revised single-calendar prototype and handoff. Latest UI commit separates live Current Tithi from the 06:00 Udaya Tithi proxy and removes the misleading countdown; the proxy is not location-specific sunrise and astronomy remains simplified. Phone/tablet/desktop responsive browser verification is still outstanding; no responsive pass or final UI sign-off is claimed. |
| Frontend | `feature/frontend-...` (create when started) | Not started | Wait for approved UI/UX handoff and API contract before dependent implementation/integration. |
| Integration | `feature/integration-...` (create when needed) | Blocked | Requires an implemented frontend feature and matching backend API contract/endpoint. |

## Current confirmed decisions

- Repository: `Achintya-cell710/iks-app-project` (private).
- Default branch: `main`; do not use for in-progress development.
- Backend working branch: `feature/backend-setup`.
- Member 4 research-only review branch: `research/iks-gate1-revision`; excludes `index.html` UI changes.
- Member 3 UI/UX branch: `feature/uiux-regional-dates-nakshatra`; PR #3 is open and unmerged.
- Backend: Python + FastAPI; SQLite/PostgreSQL choice and database layer to be implemented when required.
- Frontend framework and web/mobile packaging remain to be confirmed by the team.
- The uploaded `kaladrishti.html` is the desired visual reference direction; see `design/REFERENCE_DESIGN.md`. The visual design still requires formal UI/UX refinement and approval.
- The product name is shown as KalaDrishti in the visual reference; confirm before treating it as a final naming decision.

## Immediate next action

**Member 4 — maintain the revised Gate 1 research submission.** PR #4 is the active research-only handoff and is awaiting the next reviewer pass. Address any further research comments on `research/iks-gate1-revision`; keep UI work on its own workstream. The next substantive decisions (reference edition/year, baseline station/city, sunrise-versus-current display, sidereal convention/ayanamsha, regional profile, festival scope and Hora duration) require project-lead/domain approval. Do not treat the research as an implementation contract, begin production date/location calculations, merge the PR, or mark Gate 1 accepted before approval.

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


## Member 4 research revision — 2026-12-13 (PR #4 reviewer follow-up)

- Maintained the research-only branch `research/iks-gate1-revision`, based on `main`; UI implementation remains excluded.
- Corrected branch metadata across the Panchang/Hora specifications and Tithi notes.
- Completed Tithi source verification with exact section/article and printed-page details, including Sewell & Dīkshit Article 29 (printed p. 13) for the Paksha-ordinal versus full-month Amavasya numbering distinction.
- Added a dated-provenance IMD daily-entry transcription fixture for 13 December 2026. It is explicitly a manual transcription of the dynamic online entry, not an archived official PDF or screenshot.
- Documented IMD beyond-midnight notation: `30:05` resolves to 06:05 IST on 14 December 2026 while remaining part of the 13 December sunrise-based Panchang entry.
- Added a 13 December 2026 Current Tithi/Udaya Tithi regression case: Chaturthi ends at approximately 16:48 IST; at 17:21 IST Current Tithi is Panchami while Udaya Tithi remains Chaturthi.
- Kept the Hora comparison separate: 12+12 independently normalized day/night intervals versus the translator's 1/24-of-a-day wording and the explicitly interpretive equal-24-part/Ahoratra model. **Hora duration: Pending Project Decision**; neither model is approved.
- Updated the UI/UX tracker row to the actual Member 3 branch and PR #3 state; responsive browser verification remains outstanding.
- Reference edition/year, baseline station/city, sunrise-versus-current display, sidereal convention/ayanamsha, regional profile and festival scope remain open project decisions.
- PR #4 remains open and in draft. No merge, Gate 1 acceptance, or implementation approval has occurred.
