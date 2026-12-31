# UI/UX Reference — KalaDrushti Prototype

This document records the visual direction supplied by the project lead in the HTML prototype `kaladrishti.html`. It is a design reference for the UI/UX workstream, not a final approved design system or a source of authoritative Panchang data.

## 1. Overall direction

- Mobile-first, responsive application.
- Cosmic / celestial visual language with a dark indigo night-sky background.
- Elegant, educational and atmospheric rather than a dense traditional almanac.
- Blend Indian calendar concepts with modern astronomy visualisations.
- The product name shown in the prototype is **KalaDrushti / कालदृष्टी**. The project lead has since approved **KalaDrushti** as the permanent product name. Preserve the approved visual design; this is a naming update, not a redesign.

## 2. Visual system from the reference

| Element | Reference direction |
|---|---|
| Main background | Deep indigo/navy `#060918` |
| Secondary background | Indigo `#0B1026` |
| Primary accent | Saffron/orange `#F28C28` |
| Secondary accent | Warm gold `#E3B04B` |
| Data/highlight accent | Cyan `#6FE3FF` |
| Main text | Soft white `#EEF1FF` |
| Muted text | Blue-grey `#9AA3C7` |
| Surfaces | Translucent glass-like cards, subtle white borders and backdrop blur |
| Display typography | Orbitron-style geometric display face |
| Body typography | Sora-style clean sans serif |
| Devanagari | Noto Sans Devanagari or a visually compatible readable font |

Use glows sparingly for focus/highlights. Maintain legible contrast and avoid turning every surface into a high-intensity neon element.

## 3. Main application structure in the reference

The revised application has six primary navigation destinations:

1. **Today** — branded date/location header; one Indian National (Shaka) date row (Marathi in Maharashtra, Hindi elsewhere once the state is confirmed); central Moon-phase visual with orbital rings; current Tithi and progress; cards for Nakshatra, Yoga, Karana, Vara and current Hora.
2. **Sky** — circular 27-Nakshatra wheel with current segment highlighted and a short explanatory panel.
3. **Calendar** — month grid, previous/next month controls, selected-date summary and markers for Ekadashi, Purnima and Amavasya.
4. **Grahas** — planetary associations and the current-Hora card with a detailed 24-period timetable. Production Hora uses the selected variable-duration sunrise/sunset convention; the current equal-hour preview is demo-only.
5. **Eras** — explanatory calendar/era wheel and cards for Gregorian, Shaka and Vikram Samvat contexts.
6. **Learn** — interactive Tithi Lab showing the Sun–Moon angular relationship, plus expandable educational sections about Indian astronomers and calendar concepts.

The reference also has a brief splash/brand entrance, subtle star-field animation, glass cards, rounded calendar cells, restrained orbit/ring motion, and visible focus states.

## 4. Interaction and responsive expectations

- Preserve six primary navigation destinations (Today, Sky, Calendar, Grahas, Eras and Learn) with a compact mobile treatment; adapt thoughtfully for wider screens rather than simply stretching the mobile layout.
- Keep the Today screen's Moon visual as the primary focal point.
- Make the Nakshatra wheel readable and usable, including an accessible text alternative.
- Calendar selection and month navigation must be keyboard/touch accessible.
- Tithi Lab should clearly communicate that it is an educational angular demonstration.
- Respect `prefers-reduced-motion`; keep animations subtle and non-essential.
- Provide visible focus states, accessible labels and adequate contrast.
- The reference uses a narrow app shell (maximum width approximately 440px); the designer should explore sensible tablet/desktop layouts as part of the responsive handoff.

## 5. Prototype functionality that is NOT production-ready

The supplied HTML is a visual/interaction prototype. Do not reuse its calculated values as real Panchang output.

Specifically:
- Its `pj()` JavaScript function uses simplified approximate Sun/Moon position formulas and an approximate ayanamsha.
- It does not use a selected production ephemeris, validated calculation conventions or a proper location-aware Panchang service.
- Location selection includes manual city selection and browser geolocation. GPS coordinates alone do not determine the state in this prototype; the user must choose a city/state before regional date language is selected. Production must use reliable reverse geocoding or explicit user confirmation, never nearest-city guessing.
- Tithi end-time and calendar values are approximate prototype values, not reference-validated timings.
- The Tithi Lab slider is an educational demonstration, not an astronomical ephemeris calculator.
- Astronomer descriptions and historical claims in the prototype must be checked by the IKS research workstream before publication.

Use clearly labelled placeholder/mock data only in design exploration. Do not present the prototype's astronomy or calendar values as verified.

## 6. UI/UX workstream deliverables

Member 3 should use this reference as the starting visual direction and prepare:

- A screen/user-flow map for Today, Sky, Calendar, Grahas, Eras and Learn.
- Refined wireframes and high-fidelity designs for the MVP screens.
- A reusable colour, typography, spacing, border, radius and elevation/glass-surface token set.
- Reusable components for cards, navigation, calendar cells, badges/markers, the Moon visual, Nakshatra wheel, and educational accordions.
- Responsive states for phone, tablet and desktop.
- Loading, empty, error, selected, disabled and success states where relevant.
- Accessibility and reduced-motion notes.
- A Figma or equivalent handoff with exportable assets / implementation notes.

## 7. Dependencies and approval

Member 3 may begin **visual exploration, design audit and wireframes based on this reference now**. This does not approve final product content, final screen design or production UI.

Before final UI/UX sign-off:
- Coordinate terminology and educational content with Member 4's IKS research.
- Identify where real Panchang values, locations, dates and timings will appear.
- Review the eventual backend/API contract before designing detailed data/error states.
- Submit the design handoff for explicit project-lead/team approval.

Frontend implementation remains gated on approved UI/UX handoff and an agreed backend API contract.

## 8. Source

Source reference: project lead's uploaded `kaladrishti.html` interactive prototype, reviewed on 2026-12-09. The HTML is the visual reference; this document captures its design direction and known prototype limitations for cross-workstream handoff.


## 9. Revised project-lead decisions (2026-12-13)

The revised primary navigation has six destinations: Today, Sky, Calendar, Grahas, Eras and Learn. It requires one calendar only—the Indian National/Shaka Calendar—with Marathi presentation in Maharashtra and Hindi presentation outside Maharashtra after the state is reliably identified. Hora is in release one, with a current-Hora card and 24-period timetable using variable durations in production.

The detailed revised screen, responsive, component, typography, interaction, accessibility and state handoff is maintained in [REVISED_UI_UX_HANDOFF.md](REVISED_UI_UX_HANDOFF.md). The HTML prototype branch includes six navigation destinations, a single Shaka calendar date row, a GPS flow that no longer guesses state from the nearest city, and an explicit current-Hora card beside a clearly labelled equal-slot demo timetable.

**Important:** current prototype astronomy/Hora and calendar values remain illustrative. The Shaka date display still requires official-reference validation. GPS state detection requires production reverse-geocoding or explicit user confirmation. The equal-hour Hora preview is not the approved production duration model. Do not treat these values as production-ready or merge this branch without project-lead approval.


## 9. Revised scope and data-safety notes (2026-12-13)

- Navigation has six destinations: Today, Sky, Calendar, Grahas, Eras and Learn.
- Show one calendar only: the Indian National (Shaka) Calendar. Never display a Gregorian date under a Shaka label; if the Shaka formatter fails, show an unavailable state.
- The fixed city list in `index.html` is prototype-only and must not be used to infer nearest city or administrative state. Production requires reliable reverse geocoding or explicit user confirmation.
- Responsive layout expectations are documented for phone, tablet and desktop in `design/REVISED_UI_UX_HANDOFF.md`. Actual viewport verification evidence must be recorded separately and only after running the page at those sizes.
