# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file when repository state or verification evidence changes.
>
> **Current snapshot:** 2026-12-28. This section supersedes the older status snapshots archived below.

## Overall status

**Current baseline:** `main`  
**Baseline commit:** `23849de7ec41c9055a59c7a5df0c3fea9badc6a8`  
**Latest performance change:** PR [#96](https://github.com/Achintya-cell710/iks-app-project/pull/96), merged.  
**Release posture:** the website and Android debug package build successfully, but authoritative Panchang production output remains blocked on scientific convention approval and independent reference validation.

| Workstream | Current state | Latest evidence / blocker |
|---|---|---|
| Frontend and approved UI | Implemented on `main` | Single-page KalaDrishti website with the approved visual baseline, welcome sequence, location selection, calendar, astronomy/learning screens and regional Utsav module. Do not replace the design without a project decision. |
| 120Hz performance | Implemented and merged | PR #96 adds a 120Hz elapsed-time frame pacer, live reduced-motion handling and refresh-rate regression tests. CI passed on the final PR revision. Device-level profiling on physical 60/90/120/144Hz hardware is still outstanding. |
| Frontend CI | Passing | Main push workflow run #83 passed **25 Node tests**, including 6 frame-pacer tests. The workflow now runs on pushes to `main`. |
| Android packaging | Passing | Android APK workflow run #129 passed all build and APK verification steps. The APK contains the current main website baseline, regional datasets and approved launcher resources. Artifact: `kaladrishti-debug-apk-r2`. |
| Backend API and calculation layers | Implemented behind gates | Versioned v1 contract, calculation services, response assembly, preview endpoint, validation and fail-closed production route are present on `main`. Backend CI passed **120 tests** on the latest backend error-path suite (PR #90). |
| Frontend/API integration | Intentionally isolated | `assets/panchang-api-client.js` is hardened and tested but is not imported by `index.html`. Do not connect it to production UI until convention and validation gates are accepted. |
| Astronomy conventions | Pending approval | Skyfield + JPL DE440s is documented as a technical candidate. Ayanamsha and sunrise definition remain unapproved; preview output is explicitly non-authoritative. |
| IKS research and references | Partially complete | Gate 1 research handoff was approved on 2026-12-13. IMD 2027 solar references, Kalnirnay transcription verification, Purnima interpretation review and Hora duration decision remain open. |
| Deployment alignment | Needs reconciliation | GitHub Pages deployment after PR #96 succeeded. Render's Panchang API service still tracks `feature/current-panchang-api-refresh` with auto-deploy disabled; Utsav preview tracks `feature/utsav-darshan-maharashtra`. Neither Render service was changed by this pass. |

## Confirmed project decisions and hard constraints

- `main` is the definitive development baseline. Make future changes on focused feature branches and merge only after tests pass.
- Preserve the approved KalaDrishti UI, logo, welcome animation, location flow and regional calendar experience.
- Keep production Panchang fail-closed. Never display preview calculations as authoritative.
- No ayanamsha, sunrise threshold, Hora-duration model or regional observance rule may be silently selected.
- The isolated frontend API client must remain unconnected until scientific conventions and independent reference validation are approved.
- Treat printed Kalnirnay and IMD reference material as source evidence; do not infer observance dates from a Tithi end time alone.
- A successful CI build proves the tested package/build path, not smooth animation on every physical device. Device profiling remains a separate verification task.

## Open research and decision gates

| Gate / item | Status | Required evidence |
|---|---|---|
| Gate 1 Panchang/Hora research | Approved 2026-12-13 | Research package accepted; individual unresolved conventions remain open. |
| Gate B astronomy provider | Research recommendation submitted in draft PR #68 | Confirm provider provisioning/provenance and complete independent validation; no wholesale merge of the divergent provider branch. |
| Ayanamsha and sidereal convention | Pending | Explicit project decision with documented tradition/reference basis. |
| Sunrise definition | Pending | Approved horizon/refraction/location convention and independent station/date comparisons. |
| Hora duration | Pending project decision | Choose and document the duration model before treating Hora times as authoritative. |
| Maharashtra solar references | In progress, PRs #27/#28 | Obtain/verify 2027+ IMD/PAC references, station provenance, reuse terms and tolerances. |
| Kalnirnay 2027 reference | In progress, PR #29 | January 1–9 first transcription batch exists; second-person verification pending; no rows are production-verified. |
| Purnima interpretation | Draft PR #26 | Acharya/regional review and concrete examples before any automated observance recommendation. |
| Production API activation | Blocked | All convention decisions, independent reference validation, deployment configuration and explicit release acceptance. |

## Immediate next work

1. Complete the physical-device performance pass for the starfield, screen transitions, backdrop filters and welcome animation across representative refresh rates and low-power devices.
2. Reconcile Render deployment branches with the approved main baseline only after the backend release gates are satisfied; verify API health and configuration before any deployment.
3. Continue the open research gates: ayanamsha, sunrise, Hora, IMD 2027 coverage and Kalnirnay transcription review.
4. Add end-to-end tests for the production contract and the non-production preview path without enabling authoritative output.
5. Keep the API client isolated until the project has approved conventions and reference-validation evidence.

## Verification record — 2026-12-28

- PR #96 merged into `main`; frontend test workflow passed on the final PR revision.
- Main frontend test workflow run #83: **25 passed, 0 failed**.
- Main Android APK workflow run #129: **success**, including APK assembly, packaged asset verification, launcher resource verification and artifact upload.
- GitHub Pages build and deployment after the main update: **success**.
- Backend API test workflow run #132 for PR #90: **120 passed, 1 non-fatal Starlette/httpx deprecation warning**.
- Panchang API client remains isolated; no production API activation or Render deployment was performed.
- PR #91 was closed as superseded by merged PR #92.

## Historical status snapshots

The dated entries below are retained as project history. They are not the current branch or workstream status.

## UI/UX resubmission — 2026-12-13

| Workstream | Branch | Status | Evidence / blocker |
|---|---|---|---|
| UI/UX (Member 3) | `feature/uiux-regional-dates-nakshatra` | Resubmission in progress | UI-only changes are isolated from Panchang/Tithi research, which is submitted separately in PR #4. Shaka formatting has a safe unavailable state; the fixed city list is documented as prototype-only. Actual phone/tablet/desktop viewport verification evidence remains required before this PR is marked ready. |

**Production constraints:** the curated fixed city list is not authoritative location coverage. Use a reliable reverse-geocoding provider's administrative-state result, or require explicit user confirmation. Never substitute a Gregorian date when Shaka formatting fails. Keep PR #3 open and unmerged pending project-lead approval.
