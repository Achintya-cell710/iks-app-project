# Maharashtra Solar Timings — IMD/PAC Validation Plan

Status: research plan and source inventory; not production-certified.
Scope: Maharashtra cities only. Initial engineering reference: Pune.
No application code, Panchang calculation, Tithi convention, or festival date is changed by this document.

## 1. Goal

Display reliable local sunrise and sunset timings for supported Maharashtra cities and use the verified local sunrise as an input to the approved sunrise-day Panchang resolver. Keep the astronomical Tithi transition instant separate from its local civil-time context and from observance-date rules.

## 2. Official source inventory

### IMD / Positional Astronomy Centre (PAC)

1. PAC station-wise Sun/Moon rise-set tables:
   https://packolkata.imd.gov.in/download/smrs/smrs.htm
   - The page currently advertises data from 15 December 2025 through 31 December 2026.
   - Maharashtra station links visible in the index include Akola, Aurangabad, Kolhapur, Mumbai, Nagpur, Nasik and Pune.
   - These are station-specific tables and include coordinates plus daily Moonrise, Moonset, Sunrise and Sunset.
   - This is the strongest directly relevant official source located for city-by-city validation.
2. Indian Astronomical Ephemeris:
   https://mausam.imd.gov.in/responsive/indianAstronomicalEphemeris.php
   - Annual PAC publication. Part III contains tables of sunrise, sunset, moonrise and moonset.
   - Need to inspect the relevant year/edition and station coverage before using it as a data feed.
3. Rashtriya Panchang:
   https://mausam.imd.gov.in/imd_latest/contents/rashtriy_panchang.php
   - Includes sunrise, sunset, moonrise and moonset for four metropolitan cities, alongside Tithi and other Panchang elements.
   - Useful as an authoritative cross-check, but not sufficient alone for every Maharashtra city.
4. PAC Positional Astronomy service description:
   https://mausam.imd.gov.in/responsive/servicesPosAstro.php
   - Identifies PAC as the Government of India's nodal office for positional astronomy and national calendar data.
5. IMD National Data Centre Pune:
   https://dsp.imdpune.gov.in/
   - Official data-service portal; the portal describes access to astronomical data supplied online by PAC Kolkata. Confirm access, licensing/terms, formats and charges before any automated ingestion.

### Direct station files discovered

- Akola: https://packolkata.imd.gov.in/download/smrs/Akola.pdf
- Aurangabad: https://packolkata.imd.gov.in/download/smrs/Aurangabad.pdf
- Kolhapur: https://packolkata.imd.gov.in/download/smrs/Kolhapur.pdf
- Mumbai: https://packolkata.imd.gov.in/download/smrs/Mumbai.pdf
- Nagpur: https://packolkata.imd.gov.in/download/smrs/Nagpur.pdf
- Nasik: https://packolkata.imd.gov.in/download/smrs/Nasik.pdf
- Pune: https://packolkata.imd.gov.in/download/smrs/Pune.pdf

The PAC index currently lists a fixed coverage window ending 31 December 2026. Do not assume those PDFs cover 2027 or later. Obtain the correct annual edition/data release for the dates the app will display.

## 3. Initial city coverage

Phase 1 station set, based on official PAC station links:
- Pune (primary reference)
- Mumbai
- Nagpur
- Nashik (PAC file spelling: Nasik)
- Kolhapur
- Chhatrapati Sambhajinagar (PAC file currently labelled Aurangabad)
- Akola

Phase 2 can add other Maharashtra cities only after an official station table or a documented validated calculation method is available. Do not silently treat a nearby station as the city itself. If a nearby station is used, disclose its name and coordinate distance and require approval.

## 4. What to validate

For each station and date:
- Source station name and published latitude/longitude.
- Source edition, date range, retrieval date and exact PDF/page or table row.
- Sunrise and sunset values, preserving the source's stated time basis and precision.
- Comparison against the application's independent calculation using the exact station coordinates and approved solar-event definition.
- Difference in seconds/minutes, expected tolerance, and disposition.
- Edge cases: date boundaries, leap days, timezone handling, unusual high-latitude logic (not expected for Maharashtra), and missing/blank source events.

Use Asia/Kolkata for Maharashtra civil display. Retain the source's original time basis in provenance; do not assume every document's convention without checking its explanatory notes.

## 5. Tithi integration rules

- Tithi is derived from the geocentric apparent Sun–Moon angular separation under the project's approved Panchang convention. It is not recalculated independently for each city merely because sunrise differs.
- A Tithi transition is an astronomical instant. Render it in the user's local time zone (Asia/Kolkata for Maharashtra) and preserve the underlying instant.
- Local sunrise determines the sunrise-based Panchang-day boundary and which Tithi is present at that sunrise.
- Sunset, moonrise, or another reference period may matter for a specific observance only when the corresponding rule has been researched and approved.
- Do not infer a universal Purnima rule from sunset presence. Do not use a sunrise/sunset marker as a substitute for an observance-specific rule.
- Keep Tithi interval, Tithi-at-sunrise, Tithi-at-sunset, astronomical Full Moon instant, and recommended observance date as separate fields/concepts.
- The current prototype's approximate solar calculation and fixed 06:00 proxy are not official IMD data and must not be labelled as such.

## 6. Data model proposal

Each solar event record should include:
- city_id, displayed_city_name, source_station_name
- latitude, longitude, timezone
- local_date, sunrise_local, sunset_local
- event_time_utc (or offset-aware ISO timestamp) for computation
- source_agency, source_publication, source_url, source_edition, source_page_or_row
- source_retrieved_at, source_precision, source_time_basis
- calculation_method/version, validation_delta_seconds, validation_status
- reviewer, review_date

Do not store only formatted HH:MM strings as the canonical value. Store a timestamp and derive display text from it.

## 7. Acceptance gates

1. Confirm the PAC annual source coverage for the target release year (especially 2027 onward).
2. Obtain/inspect all seven station files and archive their provenance and source rows.
3. Compare the current solar algorithm against PAC values across representative dates through the year, including solstices/equinoxes and month boundaries.
4. Agree and document a tolerance with the astronomy/research reviewer; investigate outliers rather than averaging them away.
5. Confirm the project's approved sunrise definition and time-zone handling with the backend/API owners.
6. Verify that the backend returns the same Tithi transition instant while resolving local sunrise-day membership for each city.
7. Have the research lead and qualified reviewer sign off before enabling production observance recommendations.
8. Only then add the validated data path to the UI. Until then, label values as calculated estimates or unavailable, not official IMD.

## 8. Current finding / limitation

The official PAC station index is a promising source for seven Maharashtra cities, but the currently advertised station-table range ends on 31 December 2026. The project must secure the applicable 2027+ PAC tables or inspect the annual Indian Astronomical Ephemeris before implementing a future-year official-data claim. This document does not copy the PAC tables into application assets and does not grant reuse rights; confirm the publication's reuse/redistribution terms first.

## 9. Primary references

- IMD PAC station rise/set index: https://packolkata.imd.gov.in/download/smrs/smrs.htm
- IMD Indian Astronomical Ephemeris: https://mausam.imd.gov.in/responsive/indianAstronomicalEphemeris.php
- IMD Rashtriya Panchang: https://mausam.imd.gov.in/imd_latest/contents/rashtriy_panchang.php
- IMD PAC Positional Astronomy: https://mausam.imd.gov.in/responsive/servicesPosAstro.php
- IMD National Data Centre Pune: https://dsp.imdpune.gov.in/
