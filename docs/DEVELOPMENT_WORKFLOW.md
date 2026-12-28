# Development Workflow and Quality Gates

> **This is the operating agreement for every IKS App workstream and every AI-assisted project conversation.**
>
> Read this document and `docs/PROJECT_CONTEXT.md` before doing project work. The repository is the shared source of truth across backend, frontend and UI/UX work.

## 1. Core rule: work in verified stages

We will work deliberately, not rush from one feature to the next. Each stage has a defined output and a gate. A gate is passed only when:

1. Its required artifact/code has been added to the correct repository branch.
2. The specified checks have actually been run and their results are available.
3. The user has reviewed the result and explicitly confirmed that the stage is accepted, or has explicitly delegated autonomous execution for that defined engineering scope.

**Delegated autonomy:** when the project lead explicitly asks the assistant to proceed end-to-end without routine check-ins, the assistant may implement, test, debug, open/merge focused PRs and maintain project documentation within that scope. This does not authorize choosing unresolved scientific/ritual conventions, claiming authoritative Panchang output, or performing production release/deployment before those hard gates are accepted.

**If any requirement is missing, stop at that gate.** Explain exactly what is missing. Routine engineering work may continue under explicit delegation; domain decisions and production release still require the appropriate project approval.

A file existing on GitHub is not proof that it works locally. A command being suggested is not proof that it was run. Clearly distinguish:
- **Added:** committed to a branch.
- **Locally verified:** the user ran it and shared the result, or an available execution environment ran it.
- **Accepted:** the user explicitly approved the stage.

Never label work "complete" when only the first state is known.

## 2. Shared source of truth

Every workstream must read and respect:

- [Project context](PROJECT_CONTEXT.md) — goals, roles, stack, implementation status and domain assumptions.
- [Development workflow](DEVELOPMENT_WORKFLOW.md) — this file, including gates and stop rules.
- [Workstream status](WORKSTREAM_STATUS.md) — current branch, owner/workstream, latest verified state and blockers.
- [Root README](../README.md) — project entry point.

When a workstream finishes a gate, update `WORKSTREAM_STATUS.md` and the relevant context/contract document on its branch. Include the commit/PR link and test evidence where possible. If a branch has not received another workstream's latest documentation, fetch/pull or inspect the latest shared version before proceeding.

Separate ChatGPT conversations are not automatically joined. To keep them coordinated, each new conversation must be given the repository links above and told to inspect the latest repository state before proposing or editing anything. The repo documents and GitHub commits/PRs are the handoff between conversations.

## 3. Workstreams and branch convention

Use separate feature branches so work stays reviewable:

- Backend: `feature/backend-...`
- UI/UX: `feature/uiux-...`
- Frontend: `feature/frontend-...`
- Integration/fixes: `feature/integration-...`

Do not push unfinished work to `main`. Do not merge or overwrite another workstream's files. Before editing, inspect the current branch, recent commits and files. Keep commits small and descriptive.

### Responsibilities

| Workstream | Owns | Must coordinate with |
|---|---|---|
| IKS research / product requirements | Definitions, source references, regional assumptions, acceptance criteria | Backend and UI/UX |
| UI/UX | User flows, information hierarchy, wireframes, visual system, responsive states and design handoff | Product/research and frontend |
| Backend | Calculation conventions, calculation modules, data models, API schemas/routes, tests and API documentation | IKS research and frontend |
| Frontend | Browser application, components, routing, API client, loading/error/empty states and responsive behaviour | UI/UX and backend |
| Integration | End-to-end checks, cross-origin setup, regression, release readiness | All workstreams |

## 4. Stage gates and dependencies

### Gate 0 — Repository and environment readiness

**Required:** repository access, working feature branch, documented local setup, dependencies installed and baseline checks run.

**Current project state (2026-12-28):** `main` is the definitive baseline. Frontend CI run #91 passed 31 Node tests; Android APK run #131 built the current main website and PR #101 run #132 passed explicit packaged asset verification; backend CI passed 120 tests on the latest backend error-path suite. Use `docs/WORKSTREAM_STATUS.md` for full evidence and open blockers.

**Stop condition:** never describe code as locally tested unless it was run in a local environment. Use current CI evidence for repository verification, and record the exact commit/run that passed.

### Gate 1 — Product scope and IKS requirements

**Required outputs:**
- agreed MVP feature list and acceptance criteria;
- definitions and user-facing terminology for each IKS/Panchang concept;
- named source/reference for domain claims;
- explicit regional/tradition assumptions and known variations;
- a list of unresolved questions.

**Current status:** the Gate 1 Panchang/Hora research handoff was approved by the project lead on 2026-12-13 (PR #4 remains open/draft by instruction). That approval does not resolve the remaining astronomy, sunrise, regional, festival or Hora conventions.

**Acceptance:** user/team reviews and approves the scope and domain assumptions.

**Stop condition:** do not build a user-facing calculation or describe one as authoritative while its required convention/source is undecided.

### Gate 2 — UI/UX design handoff

**Required outputs:**
- key user journeys and navigation map;
- wireframes for the MVP screens;
- approved visual direction, typography, spacing, colours and reusable components;
- responsive layouts for desktop and mobile;
- component states (loading, empty, error, success, disabled) and accessibility notes;
- exported design references/assets or a clear Figma handoff.

**Current status:** the approved KalaDrishti visual baseline is implemented on `main`. Preserve the current UI, logo, welcome animation, navigation and location flow; do not restart visual exploration without a project decision. Physical phone/tablet/desktop verification remains a separate quality task.

**Acceptance:** user/team reviews the designs and explicitly approves the screens and design handoff.

**Stop condition:** frontend must not invent a new visual system or implement unfinished/unclear screens. It may do only explicitly approved scaffolding while waiting for the design gate.

### Gate 3 — Backend/API contract

**Required outputs:**
- endpoint paths and HTTP methods;
- query/path parameters, required fields, types and validation rules;
- response JSON schemas and representative examples;
- error response format and status codes;
- date, time-zone, latitude/longitude, sunrise and calculation-convention metadata;
- OpenAPI/Swagger review and a versioned contract document.

**Current status:** the versioned Panchang v1 contract was implemented in PR #67 and extended by the merged calculation/preview work. The frontend client is hardened and tested but intentionally remains isolated from `index.html`. Production integration is blocked on scientific convention approval and independent validation.

**Acceptance:** backend and frontend agree on the contract; user/team approves it before production frontend integration.

**Stop condition:** frontend must not guess field names, response shapes, units, time zones or calculation assumptions. Use clearly labelled mock data only for a design prototype, never as evidence of live backend integration.

### Gate 4 — Backend vertical slice

Implement one complete feature at a time, preferably Daily Panchang:

1. pure domain calculation functions;
2. unit tests including boundaries and invalid inputs;
3. service-layer logic and data/ephemeris integration;
4. API schema and route;
5. API/integration tests;
6. validation against an agreed reference and documented calculation conventions.

**Current status:** calculation services, response assembly and a disabled-by-default non-production preview endpoint are present on `main`. Backend CI passed 120 tests on the latest backend error-path suite. The production endpoint remains fail-closed; independent ephemeris/reference validation and convention approval are incomplete.

**Acceptance evidence:** passing test output, successful Swagger request/response, documented reference comparison and explicit user/team approval.

**Stop condition:** do not begin the next dependent feature or claim astronomical accuracy while tests or reference validation are pending.

### Gate 5 — Frontend implementation

Implement only approved screens and consume the agreed API contract. Keep view components, API client and presentation data concerns separated. Include loading, error, empty and success states.

**Current status:** the website baseline is implemented on `main`; frontend CI passed 31 Node tests, Android APK run #131 built the main website, and PR #101 run #132 explicitly verified the packaged frame-pacer and full-logo assets. The API client remains intentionally unconnected until production calculation conventions are approved.

**Acceptance evidence:** frontend builds/runs locally, lint/tests pass where configured, screens match the approved design, and API calls use the agreed schema.

**Stop condition:** when design assets, API contract or required backend endpoint is missing, pause that dependent work. Report the blocker and wait for the upstream gate to pass.

### Gate 6 — Integration and end-to-end verification

Run frontend and backend together. Test:
- successful and invalid requests;
- loading, empty and API-error states;
- date/location/time-zone changes;
- CORS and local environment configuration;
- desktop and mobile viewport behaviour;
- real Panchang values against approved reference cases;
- regression tests after fixes.

**Current status:** end-to-end production Panchang integration is not yet accepted because the authoritative API remains fail-closed and the Render API service is still configured on a feature branch with automatic deploy disabled. Do not change Render production configuration until the scientific gates are complete.

**Acceptance:** user/team tests the integrated feature and explicitly approves it.

### Gate 7 — Release / demonstration readiness

Required: reviewed pull requests, no secrets committed, setup instructions tested from a clean checkout, known limitations documented, evidence/screenshots or demo flow prepared, and final user/team approval.

**Current status:** not release-ready. GitHub Pages and the Android debug APK build passed, but scientific conventions, independent Panchang reference validation, deployment alignment and physical-device testing remain open.

Do not perform a production release/deployment or call the MVP release-ready until this gate is accepted. Merges to `main` may proceed under explicit delegated engineering authority after focused tests pass; that does not waive scientific, domain or release gates.

## 5. Handoff checklist for every workstream

Before asking another workstream to continue, provide:

- branch name and latest commit/PR link;
- files added/changed;
- what is implemented versus still mocked or incomplete;
- exact commands/checks run and their results;
- decisions made and source references;
- known issues and unresolved questions;
- the precise next gate and what evidence is required to pass it.

The receiving workstream must inspect the actual repository files and commit state; it must not rely only on a chat summary.

## 6. Required opening instruction for new project conversations

Paste this at the start of each new backend, frontend or UI/UX conversation:

> You are working on the IKS App Project. First read:
> - https://github.com/Achintya-cell710/iks-app-project/blob/main/docs/PROJECT_CONTEXT.md
> - https://github.com/Achintya-cell710/iks-app-project/blob/main/docs/DEVELOPMENT_WORKFLOW.md
> - https://github.com/Achintya-cell710/iks-app-project/blob/main/docs/WORKSTREAM_STATUS.md
>
> Identify this conversation's workstream (backend, frontend, UI/UX or integration). Inspect the latest repository state and the relevant feature branch before suggesting or making changes. Follow the stage gates exactly. Do not skip ahead. If an upstream artifact, code change or test result is missing, stop at that gate and explain the missing requirement. Routine engineering can proceed under explicit delegation; unresolved scientific conventions and production release still require project-lead approval. Never claim a test passed unless its result has actually been observed. Update the shared status and handoff documents when a gate changes.

## 7. User approval is the domain and release signal

Assistant recommendations, generated files, CI status or a teammate's statement do not replace project-lead approval for scientific conventions, authoritative Panchang output, ritual/observance rules or production release. Explicitly delegated engineering authority may cover routine implementation, tests, debugging, focused PR merges and documentation, but never silently supplies those domain decisions.
