# IKS App frontend

This is the local preview for the deployed IKS app.

## What is included

- React with Vite for the browser application.
- The full app from the repository's deployed `main` page, including Today, Sky, Calendar, Grahas, Eras and Learn.
- All six screens and shared navigation are React components: Today, Sky/Nakshatra, Calendar, Grahas/Hora, Eras and Learn.
- Existing location and Panchang detail dialogs are still reused from the deployed HTML copy.
- The Today screen reads Panchang data from the frozen v1 API contract. It keeps Current and Udaya values separate and does not substitute prototype values when the API reports unavailable data.
- Each manually chosen city stores its IANA timezone with its saved coordinates. GPS locations without a known timezone are blocked with a clear setup message; the app never reuses the device timezone or guesses from coordinates.
- The current API contract requires the sunrise-based Panchang date. The frontend does not have an approved sunrise source, so it blocks the request instead of guessing from the calendar date or prototype astronomy. The backend needs to supply or resolve this date before live Today integration can be enabled.
- The frozen v1 backend contract intentionally returns `409 CONVENTION_NOT_APPROVED` until a convention is approved. The Today screen reports this and leaves both Tithi values unavailable.
- The v1 daily endpoint does not provide month-calendar or Hora data; those screens are not yet backed by this contract.
- Calendar and Festivals are prototypes and are not integrated with the v1 API. Their tithi highlights and festival dates are illustrative, not authoritative observance dates.
- Hora is a prototype and is not integrated with the v1 API. Its displayed times are illustrative, not authoritative.

## Start the app

1. Install the current Node.js LTS release. Vite 8 needs Node.js 20.19+ or 22.12+.
2. Open a terminal in the `frontend` folder.
3. Run `pnpm install` once to install the app's locked packages.
4. Copy `.env.example` to `.env.local`. The API base URL is configured there. You do not need to set a timezone: the selected city stores it with its coordinates.
5. Run `pnpm run dev` to start the local preview.
6. Open the local address printed in the terminal (usually http://localhost:5173). If that port is busy, Vite may use 5174 instead.

To make a production build, run `pnpm run build`. To run the frontend tests, run `pnpm test`.

GitHub Pages deploys only when a GitHub Release is published. The deployment job uses the `approved-release` environment; configure required reviewers for that environment in repository Settings → Environments. The job waits for environment approval before publishing. Pushes to branches and manual workflow runs do not publish the site.

GitHub Actions runs the frontend tests and production build for updates to this branch and for pull requests targeting its base branch.

The preview was locally verified with Node.js 24 and pnpm 11.25.0. `pnpm run build` succeeds. The preview source was copied from the deployed app's `main` page (blob `7e77cf7`).

## Project gates

The app still labels its astronomical estimates as prototype values. Its current preview mirrors the deployed interface; this does not connect it to the backend APIs.
