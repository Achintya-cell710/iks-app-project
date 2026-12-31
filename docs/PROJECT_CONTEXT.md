# IKS App Project — Shared Context and Handoff

> **Purpose:** This file is the durable project handoff for contributors and future AI-assisted work. Read it before proposing changes so new conversations do not restart from assumptions or contradict earlier decisions.
>
> **Last updated:** 2026-12-28


## Current verified snapshot — 2026-12-28

- `main` is the definitive baseline; current baseline commit is `547ede02014c7effcac7da233e5220010019ddf6`.
- The approved KalaDrushti website, logo, welcome animation, location flow and Utsav regional-calendar module are implemented on `main`.
- PR #96 added the 120Hz elapsed-time frame pacer; PR #98 extended regression coverage to 60/90/120/144/165/240Hz; PR #100 reduced mobile glass blur and interaction repaint cost; PR #103 added reduced-motion-aware animated selection feedback and removed pointer-only focus boxes while retaining keyboard focus visibility. Actual physical-device profiling remains outstanding.
- Frontend CI run #93 passed **32 Node tests** (0 failures), including frame-pacer, API-client and app-shell/selection-feedback regression checks.
- Android APK workflow run #131 built the current main website successfully. PR #101 run #132 passed explicit extraction checks for `assets/frame-pacer.js` and `assets/kaladrishti-full-logo.svg` from the APK. Main push run #134 also passed, including packaged website/icon verification and artifact upload. Artifact name: `kaladrishti-debug-apk-r2`.
- GitHub Pages deployment after PR #108 succeeded (workflow run #52335839226); deployment after PR #110 was queued at the time of this update.
- Backend CI for PR #110 passed **127 tests** (0 failures; one non-fatal Starlette/httpx deprecation warning). PR #105 narrows exception translation to known ephemeris-range errors; PR #106 consolidates JPL Horizons parsing around named coordinate columns; PR #109 normalizes sidereal instants to UTC; PR #110 enforces the sunrise-day interval for Current calculations. The v1 API contract and calculation services are implemented, but the production Panchang endpoint remains fail-closed.
- `assets/panchang-api-client.js` is deliberately not imported by `index.html`. Do not connect it to production UI until the scientific conventions and independent reference-validation gates are approved.
- The stale registration for a nonexistent `sw.js` was removed. No service worker/offline cache is currently shipped.
- The curated city list is prototype coverage, not nationwide coverage. Manual coordinates do not currently carry an IANA timezone/country and fall back to the device timezone unless one is supplied; this is only safe for India coordinates on an IST device, not a global guarantee. The frontend NOAA-style solar-time approximation is not authoritative Panchang data.
- Skyfield + JPL DE440s is the documented technical candidate, not a complete convention approval. Ayanamsha, sunrise definition and Hora duration remain unresolved.
- Official IMD's Indian Astronomical Ephemeris page links the 2027 download and describes Part III as sunrise/sunset and moonrise/moonset tables; it specifies J2000.5 reference epoch and terrestrial-time argument. The PAC station-wise SMRS index still lists coverage only through 31 December 2026. Inspect exact IAE 2027 city coverage; do not treat this as proof of 2027+ station-wise local data availability.
- Render's Panchang API service tracks `feature/current-panchang-api-refresh` with auto-deploy disabled; its branch is diverged from main (95 commits ahead, 161 behind). The Utsav preview service tracks `feature/utsav-darshan-maharashtra`, which is 123 commits behind main with no unique commits. Neither Render service was changed; do not switch/rebase the API branch blindly.
- Gate 1 research was accepted on 2026-12-13. Remaining research includes 2027 station-specific solar references, independent Kalnirnay transcription review and Acharya/regional review of observance interpretation.


## 1. Project overview

- **Repository:** [Achintya-cell710/iks-app-project](https://github.com/Achintya-cell710/iks-app-project)
- **Current baseline branch:** `main` (develop on focused feature branches; do not use `main` for unfinished work).
- **Default branch:** `main`
- **Visibility:** Public
- **Project name / app branding:** The repository remains `iks-app-project`; the approved app brand is **KalaDrushti (कालदृष्टी)**. The Android application ID `in.kaladrishti.app` is intentionally retained so existing installations can receive updates; legacy asset filenames and internal event identifiers are also retained for compatibility.
- **Project type:** First-year college Indian Knowledge System (IKS) team project.
- **Team size:** Four people.

The app's central idea is to explore Indian astronomy and the Indian calendrical/Panchang system through educational content and useful calendar/astronomy features.

### Proposed team responsibilities

These are working role suggestions, not immutable assignments:

1. **Backend / technical lead:** Python API, data model, calculation engine, integration and architecture.
2. **Frontend developer:** HTML/CSS/JavaScript application, responsive behaviour, browser integration and Capacitor Android packaging.
3. **UI/UX and visualisation:** Figma, interface design, charts/visualisations, frontend support.
4. **IKS research and documentation:** Panchang concepts, nakshatras, historical astronomers, references and project report.

## 2. Product scope

### Suggested MVP features

- Daily Panchang: Tithi, Vara, Nakshatra, Yoga and Karana.
- Monthly Indian calendar view.
- Nakshatra explorer.
- Sunrise and sunset for a selected location.
- Educational profiles of Indian astronomers.
- Moon phases.

Potential later additions include Sun/Moon position information, eclipses, regional calendar settings, astronomy visualisations, Sanskrit source material and quizzes. Do not treat later additions as MVP commitments without a team decision.

## 3. Technology direction

### Backend — selected for the initial implementation

- Python
- FastAPI
- Pydantic / pydantic-settings
- Uvicorn
- Pytest
- HTTPX for API tests

### Planned, not yet implemented

- SQLite for early local prototyping, then PostgreSQL when the data model is ready.
- SQLAlchemy and Alembic for database access and migrations.
- Docker for reproducible deployment.
- A Skyfield 1.55 + JPL DE440s adapter is implemented behind explicit provisioning/checksum requirements; ephemeris provenance, ayanamsha and sunrise conventions remain gated.

### Frontend — not finalised

The current approved baseline is a mobile-first single-page HTML/CSS/JavaScript application. GitHub Pages publishes the website, and the Android debug package wraps the same website using Capacitor. Earlier React/React Native exploration branches are historical and must not replace the current baseline without a project decision.

## 4. Backend status

### Current implementation — verified main baseline (2026-12-28)

The backend on `main` includes the versioned Panchang v1 contract, validation/error envelopes, isolated astronomy provider interfaces, Skyfield + DE440s adapter, calculation services for Tithi/Karana/Nakshatra/Yoga/Vara, transition searches, response assembly, a disabled-by-default preview route and regression tests. Production `/api/v1/panchang` remains fail-closed until an approved convention profile exists. Preview output is explicitly non-authoritative and must never be presented as production Panchang data.

The latest backend CI evidence is **127 tests passed** on PR #110 (0 failures; one non-fatal Starlette/httpx deprecation warning). The research-only Kalnirnay fixture branch now has automated structural tests (124 backend tests pass on that branch), but PR #29 remains draft because the first nine January rows still need independent source-photo review and the remaining months are not transcribed.

### Historical initial scaffold notes

The backend scaffold was first committed to `feature/backend-setup`. Its initial contents included:

- `backend/app/main.py`: FastAPI application factory, root endpoint and optional CORS configuration.
- `backend/app/core/config.py`: settings loaded from environment variables / `.env`.
- `backend/app/api/v1/router.py`: versioned API router.
- `backend/app/api/v1/endpoints/health.py`: health endpoint.
- `backend/app/calculations/angles.py`: degree normalisation helper for circular angles.
- `backend/app/calculations/tithi.py`: pure 1-based Tithi index from Sun/Moon longitudes.
- `backend/app/calculations/nakshatra.py`: pure 1-based Nakshatra index from Moon sidereal longitude.
- `backend/app/calculations/yoga.py`: pure 1-based Yoga index from the sum of Sun and Moon longitudes.
- `backend/app/calculations/karana.py`: pure 1-based half-Tithi position (1–60) from Moon-Sun elongation; traditional name mapping is intentionally separate and not yet implemented.
- `backend/tests/test_panchang_calculations.py`: unit tests for angle normalisation, Tithi boundaries/wrap-around and Nakshatra segment boundaries.
- `backend/tests/test_yoga_karana.py`: unit tests for Yoga boundaries/wrap-around and Karana half-Tithi positions.
- `backend/app/services/`: reserved for application services.
- `backend/app/schemas/`: reserved for request/response schemas.
- `backend/tests/test_health.py`: root and health endpoint tests.
- `backend/requirements.txt`: backend dependencies.
- `backend/.env.example`: example local configuration.
- `backend/README.md`: local setup instructions.

### Historical local status (Windows PowerShell; initial scaffold)

The developer initially:

1. Cloned the repository.
2. Checked out `feature/backend-setup`.
3. Created and activated `backend/.venv`.
4. Installed requirements using the official PyPI index.
5. Ran `python -m pytest` — **2 tests passed**.
6. Started the app with `python -m uvicorn app.main:app --reload`.
7. Saw `Application startup complete`.
8. Tested `GET /api/v1/health` in Swagger — HTTP 200 with the expected healthy JSON response.
9. Tested `GET /` in Swagger — HTTP 200 with the expected welcome JSON response.

The terminal showed a non-fatal Starlette deprecation warning about using `httpx` with `starlette.testclient` and recommending `httpx2`. The tests still passed. Review dependency compatibility before changing the test stack; do not treat this warning as a failing test.

The pure Tithi and Nakshatra modules were added and locally verified by the developer: **18 tests passed** (including the original API tests). Yoga and Karana index modules and their boundary tests have since been added to `feature/backend-setup`; the developer still needs to pull these latest changes and run the expanded suite. The Yoga and Karana tests have not yet been executed on the developer's machine.

### Run locally (Windows PowerShell)

From the repository root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --index-url https://pypi.org/simple -r requirements.txt
python -m pytest
python -m uvicorn app.main:app --reload
```

Open:
- API root: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/api/v1/health
- Swagger docs: http://127.0.0.1:8000/docs

Stop the server with `Ctrl+C`.

The developer's current local interpreter is Python 3.14.7, 64-bit AMD64. Pydantic 2.14.4 and pydantic-core 2.50.5 installed successfully from PyPI; no Python downgrade was needed.

## 5. Panchang and astronomy design notes

Keep astronomical calculations separate from HTTP route handlers. Calculation functions should be deterministic, independently testable and explicit about their assumptions.

Conceptual relationships previously discussed (where `S` and `M` are the selected solar and lunar ecliptic longitudes):

- Tithi number: `floor(((M - S) mod 360) / 12) + 1`
- Nakshatra number: `floor(M / (360 / 27)) + 1`
- Yoga number: `floor(((M + S) mod 360) / (360 / 27)) + 1`
- Karana: each half-tithi interval.
- Vara: local weekday.

These are starting mathematical definitions, **not yet a production Panchang specification**. Before implementing user-facing results, the team must decide and document the coordinate/calculation conventions, including ayanamsha, ephemeris, location handling, time zone, sunrise convention and regional calendar rules. Start/end times require finding when the relevant angular boundary is crossed, not just evaluating the index once.

Keep a clear distinction between historical Indian astronomical models and modern astronomical calculations. Traditional Panchang conventions can vary by region and tradition. Validate calculation output against a recognised reference such as the IMD Rashtriya Panchang, documenting the comparison method and any differences. Review the licence of any ephemeris library before distributing it.

## 6. Repository and collaboration conventions

- Keep `main` stable; do development on feature branches.
- Current baseline branch: `main`; use focused `feature/*`, `fix/*`, `perf/*` or `docs/*` branches for development.
- Use small, descriptive commits.
- Do not commit `.env`, credentials, API keys, local databases containing real user data, or virtual-environment folders.
- Keep `.env.example` updated when configuration variables change.
- Add tests for calculation functions and API behaviour.
- Do not merge into `main` until the team has reviewed and tested the branch.

## 7. Remaining milestones

1. Complete independent validation of the astronomy provider and secure, documented DE440s provisioning/checksum for the deployment environment.
2. Obtain explicit decisions for ayanamsha/sidereal convention, sunrise definition, Hora duration and regional observance assumptions.
3. Complete the missing 2027 IMD/PAC station references and independent Kalnirnay row-by-row verification.
4. Keep the production Panchang route fail-closed until the above decisions and validation evidence are accepted.
5. Integrate the isolated frontend API client only after the production convention profile and API response semantics are approved.
6. Run end-to-end browser and physical-device checks, including 60/90/120/144Hz performance, reduced-motion behaviour, location permissions and regional calendar selection.
7. Reconcile Render deployment branches/configuration with the approved main baseline only after release readiness is established.

## Visual design reference

The project lead supplied `kaladrishti.html` as the original visual direction. Its design language and prototype limitations are documented in [`design/REFERENCE_DESIGN.md`](../design/REFERENCE_DESIGN.md). The approved KalaDrushti UI is now implemented on `main`; preserve its screens, navigation, logo, welcome animation and visual system. Do not restart visual exploration or replace the current frontend architecture without an explicit project decision.

The prototype's approximate astronomical values and fixed city list are not authoritative. Use reviewed IKS research and the approved backend/API contract for final Panchang content and behaviour. Responsive browser and physical-device verification remains a separate quality task.

## Cross-workstream coordination and quality gates

All backend, UI/UX, frontend and integration work must follow [docs/DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md). The current branch-by-branch progress and accepted/pending checkpoints are tracked in [docs/WORKSTREAM_STATUS.md](WORKSTREAM_STATUS.md).

Proceed autonomously within the project lead's explicitly delegated scope: routine implementation, testing, debugging and low-risk fixes should not require repeated check-ins. A change being committed is not the same as being tested, and a passing test is not the same as domain or release approval. Hard gates remain mandatory for scientific convention choices, authoritative Panchang output, unresolved ritual/observance rules, and production release/deployment.

Separate ChatGPT conversations are not automatically joined. Each new workstream conversation must read the shared project context, workflow and status tracker, inspect the latest repository state, identify its workstream and branch, and hand off changes/evidence through GitHub. The repository documents and commits/PRs provide continuity between conversations.

## 8. Guidance for future conversations

When starting a new ChatGPT conversation about this project:

1. Link this file: [docs/PROJECT_CONTEXT.md](https://github.com/Achintya-cell710/iks-app-project/blob/main/docs/PROJECT_CONTEXT.md).
2. Ask the assistant to read it first and continue from the current repository state.
3. State the specific task and the branch being used if it has changed.
4. Ask the assistant to inspect the current repository before proposing edits.

This file is the shared project handoff. Update it when a team decision, architecture choice, branch, milestone or implementation status changes. It does not automatically link ChatGPT conversation threads together, but it provides a single source of truth to prevent ambiguity.
