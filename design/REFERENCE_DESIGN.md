# UI/UX Reference — KalaDrishti Prototype

This document records the visual direction supplied by the project lead in the HTML prototype `kaladrishti.html`. It is a design reference for the UI/UX workstream, not a final approved design system or a source of authoritative Panchang data.

## 1. Overall direction

- Mobile-first, responsive application.
- Cosmic / celestial visual language with a dark indigo night-sky background.
- Elegant, educational and atmospheric rather than a dense traditional almanac.
- Blend Indian calendar concepts with modern astronomy visualisations.
- The product name shown in the prototype is **KalaDrishti / कालदृष्टि**. Treat it as the current design label, but do not assume the final product naming decision has been formally approved unless the project lead confirms it.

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

The prototype has four bottom-navigation destinations:

1. **Today** — branded date/location header; central Moon-phase visual with orbital rings; current Tithi and progress; cards for Nakshatra, Yoga, Karana and Vara; Moon illumination.
2. **Sky** — circular 27-Nakshatra wheel with current segment highlighted and a short explanatory panel.
3. **Calendar** — month grid, previous/next month controls, selected-date summary and markers for Ekadashi, Purnima and Amavasya.
4. **Learn** — interactive Tithi Lab showing the Sun–Moon angular relationship, plus expandable educational sections about Indian astronomers and calendar concepts.

The reference also has a brief splash/brand entrance, subtle star-field animation, glass cards, rounded calendar cells, restrained orbit/ring motion, and visible focus states.

## 4. Interaction and responsive expectations

- Preserve a compact mobile navigation similar to the reference; adapt thoughtfully for wider screens rather than simply stretching the mobile layout.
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
- "Set location" is currently a visual chip, not a working location-selection flow.
- Tithi end-time and calendar values are approximate prototype values, not reference-validated timings.
- The Tithi Lab slider is an educational demonstration, not an astronomical ephemeris calculator.
- Astronomer descriptions and historical claims in the prototype must be checked by the IKS research workstream before publication.

Use clearly labelled placeholder/mock data only in design exploration. Do not present the prototype's astronomy or calendar values as verified.

## 6. UI/UX workstream deliverables

Member 3 should use this reference as the starting visual direction and prepare:

- A screen/user-flow map for Today, Sky, Calendar and Learn.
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
