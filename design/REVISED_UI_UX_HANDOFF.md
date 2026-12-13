# Revised UI/UX Design Handoff — KalaDrishti

**Workstream:** UI/UX (Member 3)  
**Status:** Revised draft submitted for project-lead review; not approved  
**Branch:** `feature/uiux-regional-dates-nakshatra`  
**Prototype:** [index.html](../index.html)

## 1. Product decisions incorporated

This revision follows the project lead's latest direction:

- Keep six primary destinations: **Today, Sky, Calendar, Grahas, Eras, Learn**.
- Show **one calendar only: the Indian National (Shaka) Calendar**. Remove the separate traditional Marathi lunar calendar from the interface. Use Marathi presentation in Maharashtra and Hindi presentation in locations outside Maharashtra.
- Hora is in release one: a current-Hora summary and a detailed **24-Hora timetable**.
- Keep illustrative astronomical values visibly labelled as demo/mock data until the calculation service is validated.
- Work remains on the UI/UX feature branch. Do not merge.

## 2. Navigation and user journeys

| Destination | Primary purpose | Main journey |
|---|---|---|
| Today | Understand today's date and Panchang at a glance | Open → read the single Shaka calendar date → review Moon/Tithi and five Panchang limbs → open term explanations |
| Sky | Explore the sky and Nakshatras | Open → inspect 27-Nakshatra wheel → select a Nakshatra → read details |
| Calendar | Browse dates and observances | Open → change month → select date → inspect date summary and markers |
| Grahas | Explore planetary associations and Hora | Open → explore seven day-lords → view current Hora → inspect all 24 Hora periods |
| Eras | Understand Indian time cycles | Open → explore calendar wheel, eras and regional new-year context |
| Learn | Learn core concepts | Open → use Tithi Lab → explore astronomers and calendar concepts |

All six destinations are primary navigation items. On narrow phones, use a horizontally scrollable or compact two-row navigation treatment if six labels cannot remain comfortably legible; do not shrink labels below readable sizes. On tablet/desktop, use a persistent side rail or expanded navigation.

## 3. Screen specifications

### Today
- Header with brand, Gregorian date and location selector.
- Show only the **Indian National Calendar (Shaka)** date.
- In Maharashtra, render the date and label in Marathi; outside Maharashtra, use Hindi presentation. Do not show a separate Marathi lunar calendar in cities outside Maharashtra (or as a second date row anywhere in this release).
- Moon visual and Tithi progress remain the focal point.
- Five Panchang elements retain their short explanatory popups.
- Current Hora summary card is visible in the first release and links to Grahas for the full timetable.

### Sky
- 27-Nakshatra wheel with selectable segments and accessible list alternative.
- Selected Nakshatra detail: name, deity, ruler, symbol, meaning and Pada.
- Grahas/Hora content is no longer hidden as the only route to the Grahas destination; it is surfaced through the primary Grahas tab.

### Calendar
- Month navigation, weekday headings, date grid, selected-date detail and event markers.
- Date selection must be keyboard and touch accessible.
- Clearly distinguish Gregorian grid dates from any Indian calendar metadata shown in the selected-date summary.
- Festival/observance data remains provisional until Member 4's research and backend conventions are approved.

### Grahas
- Seven graha/day-lord overview and planetary association visualisation.
- **Current Hora card:** graha name, local start/end time and current status.
- **24-Hora timetable:** ordered sequence with period number, graha ruler, start/end time and current/upcoming/past state.
- Timetable must follow the selected, research-approved variable-duration convention using local sunrise and sunset. Daytime and nighttime Hora durations are not universally 60 minutes. The current prototype's equal one-hour slots and assumed 06:00 sunrise are demo-only and must never be presented as live/accurate.
- If location or sunrise/sunset is unavailable, show an explicit unavailable state and retain a separately labelled demo preview only if needed.

### Eras
- Calendar/era wheel and explanatory cards for Gregorian, Shaka and Vikram Samvat contexts.
- Year values and epoch transitions must be marked approximate until source-reviewed and convention-defined.
- Do not imply all regional new years occur on one date.

### Learn
- Tithi Lab remains an educational angular demonstration, not an ephemeris.
- Astronomer profiles and historical statements require Member 4 source review.
- Expandable educational content must expose keyboard focus and open/closed state.

## 4. Responsive layout rules

| Breakpoint | Layout |
|---|---|
| Phone: <600 px | Single-column content; compact six-destination navigation with horizontal scroll or two rows; cards stack; Hora timetable becomes a vertical list or horizontally scrollable timeline |
| Tablet: 600–1023 px | Two-column card grids where useful; persistent bottom or side navigation depending on orientation; wheel and detail panel may sit side by side |
| Desktop: ≥1024 px | Centered max-width content; persistent left navigation; Today hero and summary use a two-column composition; calendar and detail panel side by side; Hora timetable uses a readable table/grid |

Avoid stretching the phone shell across desktop. Keep content widths bounded and line lengths comfortable. Respect safe-area insets and virtual keyboard viewport changes.

## 5. Visual tokens and typography

Retain the established cosmic visual direction:

| Token | Value / guidance |
|---|---|
| Background | `#060918` |
| Secondary surface | `#0B1026` |
| Saffron | `#F28C28` |
| Gold | `#E3B04B` |
| Cyan | `#6FE3FF` |
| Primary text | `#EEF1FF` |
| Muted text | `#9AA3C7` |
| Cards | Translucent glass surface, subtle border, restrained glow |
| Display | Orbitron-like geometric face; use sparingly for headings/data highlights |
| Body | Sora-like sans serif |
| Devanagari | Noto Sans Devanagari; use for Marathi date rows and Marathi labels |

Spacing: 4 px base unit (4/8/12/16/24/32). Cards: 16–20 px radius. Controls: minimum 44×44 px touch target. Maintain clear contrast and visible keyboard focus. Do not use colour alone to convey current Hora status.

## 6. Reusable component specifications

- **PrimaryNavigation:** six destinations, selected/hover/focus states, responsive overflow strategy.
- **DateSystemCard:** one Indian National (Shaka) calendar date, with locale/script selected by location, plus source/status note.
- **PanchangTermCard:** label, current value, “Tap to explore” affordance and accessible button semantics.
- **InfoDialog:** title, short meaning, key facts, close button, outside-click/Escape support and focus return.
- **CurrentHoraCard:** ruler, local start/end, current-state label, data freshness/source badge.
- **HoraTimetable:** 24 ordered periods, period index, ruler, start/end and state; list/table semantics and mobile stacked variant.
- **NakshatraWheel:** SVG/canvas visual plus text-list alternative and selected state.
- **CalendarGrid/CalendarCell:** selected, today, event, disabled and focus states.
- **DemoDataBadge:** persistent “Demo data” or “Illustrative preview” label placed adjacent to the affected value, not buried in footnotes.
- **Status/EmptyState:** concise message, optional retry or location action.

## 7. Interaction and accessibility

- All primary navigation destinations must work with pointer, touch and keyboard.
- Use semantic buttons for actions and tab semantics only for true in-place tab panels.
- Dialogs: move focus inside on open, trap focus, close with X/Escape/outside click, restore focus to trigger.
- Hora timetable: highlight the current period with text/icon as well as colour; expose start/end times in screen-reader order.
- Calendar: arrow-key navigation where practical; selected date announced.
- Respect `prefers-reduced-motion`; disable nonessential orbital/star animations.
- Use Marathi language metadata (`lang="mr"`) for Marathi text.
- Maintain minimum 44 px touch targets and clear focus rings.

## 8. Required UI states

| Component | States |
|---|---|
| DateSystemCard | Loading, valid/source-stamped, unavailable, stale, demo |
| Panchang cards | Loading, value, unavailable, demo |
| Current Hora | Current, next, unavailable location, sunrise pending, demo |
| Hora timetable | Loading, populated, current period, no location, calculation error, demo |
| Calendar | Loading, month populated, date selected, no events, error |
| Nakshatra wheel | Loading, selected, no data, accessible-list fallback |
| Navigation | Default, selected, keyboard focus, compact overflow |
| Location | Permission prompt, locating, selected, denied, unavailable |

## 9. Data integrity and dependencies

- The existing HTML uses simplified browser-side astronomy and placeholder calendar values. They are not production ephemeris results.
- The UI displays one calendar only: the Indian National (Shaka) Calendar. If Shaka formatting is unavailable, the UI shows “Shaka date unavailable”; it must never substitute a Gregorian date while retaining a Shaka label. The date must be validated against dated official Shaka calendar references; `Intl.DateTimeFormat` with the Indian calendar is a formatting aid, not proof of conversion correctness.
- **Prototype-only city list:** the fixed `CITIES` array is a small curated list for demonstrating manual city selection. It is not comprehensive, must not be used to infer a user's nearest city or administrative state, and must not be treated as production location coverage. GPS coordinates must not be mapped to a state by choosing the nearest city from this list. Production location flow must use a reliable reverse-geocoding provider's administrative-state result. If reverse geocoding is unavailable or ambiguous, ask the user to confirm a city/state before choosing Marathi vs Hindi; do not silently default an unresolved GPS location to Hindi.
- Shaka National Calendar formatting and conversion must be checked against the agreed official reference. Locale formatting alone is not sufficient evidence of correctness.
- Accurate Hora requires selected location, time zone, sunrise and sunset for the relevant local day, plus the agreed traditional planetary-hour sequence and variable-duration calculation. The prototype currently shows a clearly labelled equal-slot mock preview only.
- Backend and IKS research must settle ayanamsha/ephemeris, sunrise convention, regional profile and reference validation before production values are enabled.
- Demo values must carry a visible adjacent label on every affected screen and in every responsive layout.

## 10. Acceptance checklist for review

- [ ] Six primary destinations visible and functional at phone, tablet and desktop widths.
- [ ] Exactly one calendar date is shown: Indian National (Shaka); Marathi presentation in Maharashtra and Hindi presentation outside Maharashtra.
- [ ] Today includes a current-Hora summary.
- [ ] Grahas includes current Hora and all 24 ordered periods.
- [ ] GPS state comes from reverse-geocoded administrative data in production; unresolved state requires explicit user confirmation.
- [ ] Shaka date output is checked against official dated references for supported test dates/locations.
- [ ] Hora uses the selected variable-duration sunrise/sunset convention for production; equal one-hour preview remains visibly demo-only.
- [ ] Loading, empty, error, unavailable, selected and demo states are represented.
- [ ] Keyboard, touch, focus, dialog and reduced-motion behaviour reviewed.
- [ ] Member 4 reviews Marathi terminology and IKS descriptions.
- [ ] Backend confirms data/API contract and calculation assumptions.
- [ ] Project lead explicitly approves this handoff before frontend implementation/integration.

**Review status:** Submitted on feature branch only. No merge requested or performed.


## 11. Resubmission review notes (2026-12-13)

- Panchang research specification and Tithi notes are maintained in Ziyan's research-only PR #4 and are intentionally excluded from this UI-only PR.
- The Shaka date formatter has a safe unavailable state; it does not fall back to Gregorian formatting under a Shaka label.
- The fixed city list is explicitly prototype-only. Production requires reliable reverse-geocoded administrative-state resolution or explicit user confirmation.
- The branch is rebased onto the latest `main` snapshot for this resubmission. Responsive verification evidence must be recorded only after the actual page has been exercised at phone, tablet and desktop viewport sizes; no unrun test is represented as passed.
