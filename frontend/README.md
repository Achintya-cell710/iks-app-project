# IKS App frontend

This is the local preview for the deployed IKS app.

## What is included

- React with Vite for the browser application.
- The full app from the repository's deployed `main` page, including Today, Sky, Calendar, Grahas, Eras and Learn.
- All six screens and shared navigation are React components: Today, Sky/Nakshatra, Calendar, Grahas/Hora, Eras and Learn.
- Existing location and Panchang detail dialogs are still reused from the deployed HTML copy.
- Existing prototype values and interactions are preserved; no backend API calls have been added.
- Calendar festival highlights are illustrative tithi hints. Exact observance dates need the regional Panchang rules and time-of-day conventions.

## Start the app

1. Install the current Node.js LTS release. Vite 8 needs Node.js 20.19+ or 22.12+.
2. Open a terminal in the `frontend` folder.
3. Run `pnpm install` once to install the app's locked packages.
4. Run `pnpm run dev` to start the local preview.
5. Open the local address printed in the terminal (usually http://localhost:5173). If that port is busy, Vite may use 5174 instead.

To make a production build, run `pnpm run build`.

The preview was locally verified with Node.js 24 and pnpm 11.25.0. `pnpm run build` succeeds. The preview source was copied from the deployed app's `main` page (blob `7e77cf7`).

## Project gates

The app still labels its astronomical estimates as prototype values. Its current preview mirrors the deployed interface; this does not connect it to the backend APIs.
