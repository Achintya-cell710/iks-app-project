# Workstream Status

> Shared tracker for backend, UI/UX, frontend and integration. Update this file when repository state or verification evidence changes.
>
> **Current snapshot:** 2026-12-28. This section supersedes the older status snapshots archived below.

## Overall status

**Current baseline:** `main`  
**Baseline commit:** `547ede02014c7effcac7da233e5220010019ddf6`  
**Latest performance changes:** PRs [#96](https://github.com/Achintya-cell710/iks-app-project/pull/96), [#98](https://github.com/Achintya-cell710/iks-app-project/pull/98), [#100](https://github.com/Achintya-cell710/iks-app-project/pull/100) and [#103](https://github.com/Achintya-cell710/iks-app-project/pull/103), all merged.  
**Release posture:** the website and Android debug package build successfully, but authoritative Panchang production output remains blocked on scientific convention approval and independent reference validation.

| Workstream | Current state | Latest evidence / blocker |
|---|---|---|
| Frontend and approved UI | Implemented on `main` | Single-page KalaDrishti website with the approved visual baseline, welcome sequence, location selection, calendar, astronomy/learning screens and regional Utsav module. Do not replace the design without a project decision. |
| 120Hz performance | Implemented and merged | PR #96 adds a 120Hz elapsed-time frame pacer; PR #98 expands the matrix to 60/90/120/144/165/240Hz; PR #100 reduces mobile glass blur and interaction repaint work. CI passed. Device-level profiling on physical hardware is still outstanding. |
| Frontend CI | Passing | Main push workflow run #93 passed **32 Node tests**, including frame-pacer, API-client and app-shell/selection-feedback regression checks. The workflow now runs on pushes to `main`. |
| Android packaging | Passing | Android APK workflow run #131 built the current main website baseline successfully. PR #101 Android run #132 passed the strengthened APK checks, explicitly extracting `assets/frame-pacer.js` and `assets/kaladrishti-full-logo.svg` from the APK. Artifact: `kaladrishti-debug-apk-r2`. Main push run #134 also passed, including the explicit packaged website/icon verification checks. |
| Backend API and calculation layers | Implemented behind gates | Versioned v1 contract, calculation services, response assembly, preview endpoint, validation and fail-closed production route are present on `main`. Backend CI passed **127 tests** on the latest backend error-path suite (PR #90). |
| Frontend/API integration | Intentionally isolated | `assets/panchang-api-client.js` is hardened and tested but is not imported by `index.html`. Do not connect it to production UI until convention and validation gates are accepted. |
| Astronomy conventions | Pending approval | Skyfield + JPL DE440s is documented as a technical candidate. Ayanamsha and sunrise definition remain unapproved; preview output is explicitly non-authoritative. |
| IKS research and references | Partially complete | Gate 1 research handoff was approved on 2026-12-13. IMD 2027 solar references, Kalnirnay transcription verification, Purnima interpretation review and Hora duration decision remain open. The official IAE 2027 ZIP is linked from IMD but its contents are not yet inspected; the official Rashtriya Panchang 2026–27 is available in Marathi and 13 other languages with daily data and four metro-city references; PAC station-wise SMRS coverage still ends 31-Dec-2026. |
| Deployment alignment | Needs reconciliation | GitHub Pages deployment after PR #103 succeeded (workflow run #130). Render's Panchang API service still tracks `feature/current-panchang-api-refresh` with auto-deploy disabled; that branch is diverged from main (95 ahead, 161 behind). Utsav preview tracks `feature/utsav-darshan-maharashtra` (123 behind main, no unique commits). Neither Render service was changed by this pass. |

## Android animation performance pass — 2026-12-31 (in progress)

- **Branch:** `perf/android-animation-webview`
- **PR:** [#133](https://github.com/Achintya-cell710/iks-app-project/pull/133) (draft; focused Android rendering/performance scope).
- **UI constraint:** approved UI/UX, branding, eye artwork, layouts, colours, typography, spacing, navigation and visible animation design remain frozen.
- **Branch-only changes:** Android APK workflow now packages the exact tested PR/branch revision instead of hard-coding `main`; it runs the existing frontend regression suite and verifies hardware acceleration in the generated Android manifest and compiled APK. The welcome splash is removed from rendering after its exit transition so its invisible eye-filter animation and associated rendering resources are released.
- **Verification:** Android workflow run #149 passed **39 frontend tests**, built the debug APK, verified packaged website assets, regional datasets, package identity and launcher resources, and uploaded artifact `kaladrishti-debug-apk-r2`. Run #153 passed the generated manifest hardware-acceleration guard and assembled the APK, but the compiled-manifest assertion used an incorrect textual representation for AAPT's binary boolean. The assertion was corrected; run #157 is validating the corrected check.
- **Device feedback:** project lead tested the initial APK on a Samsung Galaxy A27 (8 GB, Adaptive motion smoothness) and reported noticeably better responsiveness and smoother animations. This is positive subjective feedback, not a frame-time measurement.
- **Startup warm-up iteration:** the canvas is prepared during initial load, but its continuous starfield RAF loop now waits until the welcome transition has completed and the main screen has received two paint frames. The 120 FPS pacer and adaptive/reduced-motion handling are unchanged. Inline script parsing and startup-event assertions pass; the latest commit still needs CI and on-device verification.
- **Latest build:** Android workflow run #157 completed successfully, including the compiled APK hardware-acceleration assertion; artifact `kaladrishti-debug-apk-r2` is available from that run.
- **Still required:** compare the latest APK on the Galaxy A27 for sustained animation smoothness, screen transitions, SVG motion and scrolling; obtain objective frame-time/jank data if possible. Do not claim sustained 120 Hz delivery until measured on hardware. Do not force a permanent 120 Hz mode; preserve Android's adaptive, battery and thermal policy.

## Known implementation limitations

- No service worker or offline cache is shipped. The invalid registration for missing `sw.js` was removed rather than leaving a silent 404.
- The city picker remains a curated prototype list, not nationwide place coverage.
- Manual coordinates are saved without an IANA timezone/country. The current frontend falls back to the device timezone unless the location record carries one; this is suitable for India coordinates on an IST device but must be resolved before claiming globally correct coordinate-based solar/Hora times.
- The frontend solar-time approximation is not a substitute for the approved astronomy provider or an authoritative Panchang result.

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
| Maharashtra solar references | In progress, PRs #27/#28 | Official IAE 2027 download is linked and Part III covers sunrise/sunset tables, but the PAC station-wise SMRS index currently lists only 15-Dec-2025 through 31-Dec-2026. Inspect IAE 2027 city coverage and obtain/verify 2027+ station-specific references, provenance, reuse terms and tolerances. |
| Kalnirnay 2027 reference | In progress, PR #29 | January 1–9 first transcription batch exists; second-person verification pending; no rows are production-verified. PR #29's structural validator tests pass (124 backend tests on its branch), but the research branch remains draft. The research branch's structural validator now has automated tests; PR #29 remains draft. |
| Purnima interpretation | Draft PR #26 | Acharya/regional review and concrete examples before any automated observance recommendation. |
| Production API activation | Blocked | All convention decisions, independent reference validation, deployment configuration and explicit release acceptance. |

## Immediate next work

1. Complete the physical-device performance pass for the starfield, screen transitions, backdrop filters and welcome animation across representative refresh rates and low-power devices.
2. Reconcile Render deployment branches with the approved main baseline only after the backend release gates are satisfied; verify API health and configuration before any deployment.
3. Continue the open research gates: ayanamsha, sunrise, Hora, IMD 2027 coverage and Kalnirnay transcription review.
4. Add end-to-end tests for the production contract and the non-production preview path without enabling authoritative output.
5. Keep the API client isolated until the project has approved conventions and reference-validation evidence.
6. Resolve the Render deployment drift only after reviewing service-specific branch history: the Utsav preview branch is 123 commits behind main with no unique commits; the Panchang API branch is diverged (95 commits ahead and 161 behind) and must not be switched/rebased blindly.

## Verification record — 2026-12-28 (refreshed after PR #110)

- PRs #96, #98, #99, #100, #101, #103, #104, #105, #106, #107, #108, #109 and #110 merged into `main`. PR #103 removes the pointer focus box while preserving keyboard focus and adds reduced-motion-aware animated selection feedback. PR #104 and #107 refreshed project documentation; PR #105 preserves unexpected provider exceptions; PR #106 uses strict named-column Horizons CSV parsing; PR #108 stabilizes tablet city search; PR #109 normalizes sidereal calculations to UTC; PR #110 enforces the sunrise-to-next-sunrise interval for `at`.
- Main frontend test workflow run #93: **32 passed, 0 failed**.
- Android APK workflow run #52335842014 after PR #108: **success**, including package identity, website shell, regional datasets and launcher-resource verification. Artifact `kaladrishti-debug-apk-r2` (run #52335842014).
- GitHub Pages deployment after PR #108 (run #52335839226): **success**; deployment after PR #110 is pending at the time of this snapshot.
- Backend API test workflow for PR #106: **122 passed, 1 non-fatal Starlette/httpx deprecation warning**. PR #105 added a regression test for unexpected astronomy-provider failures; PR #106 unified strict named-column JPL Horizons parsing.
- App-shell integrity tests confirm all local HTML/manifest assets exist. The stale registration for nonexistent `sw.js` was removed; no service worker/offline cache is shipped. Panchang API client remains isolated; no production API activation or Render deployment was performed.
- PR #91 was closed as superseded by merged PR #92.

## Historical status snapshots

The dated entries below are retained as project history. They are not the current branch or workstream status.

## UI/UX resubmission — 2026-12-13

| Workstream | Branch | Status | Evidence / blocker |
|---|---|---|---|
| UI/UX (Member 3) | `feature/uiux-regional-dates-nakshatra` | Resubmission in progress | UI-only changes are isolated from Panchang/Tithi research, which is submitted separately in PR #4. Shaka formatting has a safe unavailable state; the fixed city list is documented as prototype-only. Actual phone/tablet/desktop viewport verification evidence remains required before this PR is marked ready. |

**Production constraints:** the curated fixed city list is not authoritative location coverage. Use a reliable reverse-geocoding provider's administrative-state result, or require explicit user confirmation. Never substitute a Gregorian date when Shaka formatting fails. Keep PR #3 open and unmerged pending project-lead approval.
