# Maharashtra Local Solar Timings — IMD Research and Integration Plan

Status: research and implementation plan; not production-certified.
Scope: Maharashtra cities only. This phase does not enable nationwide coverage or change Panchang/Tithi calculations.

## Executive decision

Use official India Meteorological Department (IMD), Positional Astronomy Centre (PAC) city tables as the primary validation/reference source for sunrise and sunset. Use the approved astronomy provider for calculations on dates/cities where official published tables are unavailable, and label those values as calculated—not as official IMD observations. Keep the Panchang Tithi engine separate: a Tithi transition is a geocentric astronomical instant and does not shift by city; local sunrise/sunset determine how that instant falls within a location's Panchang day and observance windows.

## Official source findings (checked 26 Dec 2026)

1. IMD PAC's “Sun rise, Sun set and Moon rise, Moon set data of important stations of India” index:
https://packolkata.imd.gov.in/download/smrs/smrs.htm
The index currently states coverage from 15 Dec 2025 through 31 Dec 2026 and lists Maharashtra stations including Akola, Aurangabad, Kolhapur, Mumbai, Nagpur, Nasik and Pune.
2. The individual station PDFs provide coordinates and daily Moonrise, Moonset, Sunrise and Sunset values. Examples:
- Akola: https://packolkata.imd.gov.in/download/smrs/Akola.pdf
- Aurangabad (Chhatrapati Sambhajinagar): https://packolkata.imd.gov.in/download/smrs/Aurangabad.pdf
- Kolhapur: https://packolkata.imd.gov.in/download/smrs/Kolhapur.pdf
- Mumbai: https://packolkata.imd.gov.in/download/smrs/Mumbai.pdf
- Nagpur: https://packolkata.imd.gov.in/download/smrs/Nagpur.pdf
- Nasik (display alias Nashik): https://packolkata.imd.gov.in/download/smrs/Nasik.pdf
- Pune: https://packolkata.imd.gov.in/download/smrs/Pune.pdf
3. IMD's Rashtriya Panchang 2026–27 describes its astronomical data and explicitly explains that Tithi/Nakshatra/Yoga ending moments are geocentric events expressed in IST and require no location correction. It also explains that sunrise/sunset values are upper-limb apparent horizon timings with refraction included, and that sunrise-based day reckoning is used.
https://packolkata.imd.gov.in/panchang/en/preface
https://packolkata.imd.gov.in/panchang/en/explanation
4. IMD's Indian Astronomical Ephemeris includes a dedicated section for sunrise, sunset, moonrise and moonset tables:
https://mausam.imd.gov.in/responsive/indianAstronomicalEphemeris.php
5. IMD PAC states that its positional astronomy work uses modern astronomical formulae aligned with IAU norms:
https://mausam.imd.gov.in/responsive/servicesPosAstro.php

## Maharashtra city coverage — first verified source set

The IMD PAC city-station index includes at least these Maharashtra locations:
- Akola
- Aurangabad (source station naming retained; display alias may be Chhatrapati Sambhajinagar)
- Kolhapur
- Mumbai
- Nagpur
- Nasik (display alias Nashik)
- Pune

Do not infer that a station PDF covers every nearby district or town. A city not listed in the official station index must not be assigned another city's official values.

## Data coverage and release gate

The currently indexed station PDFs cover 15 Dec 2025–31 Dec 2026. This is not sufficient by itself for the app's full 2027 calendar. Before enabling 2027 production values:
- obtain and archive the relevant 2027 IMD/PAC station tables or Indian Astronomical Ephemeris reference pages;
- record edition, publication year, station coordinates, page/table, time basis and extraction date;
- confirm whether 2027 table definitions match the 2026–27 IMD reference conventions;
- independently compare our computed values against the IMD reference for representative dates across seasons;
- document any rounding precision and acceptance tolerance before tests are written.

No 2027 timings should be fabricated by extrapolating the 2025–26 PDF or by silently relabelling the current prototype's approximate solar algorithm as IMD data.


## First verified multi-city reference fixture — 23–24 Dec 2025

A machine-readable partial fixture is committed at `data/maharashtra-imd-solar-reference-2026.json`. Values below are transcribed from the official IMD/PAC station PDFs; times are IST at minute precision.

| IMD station | 23 Dec sunrise | 23 Dec sunset | 24 Dec sunrise | 24 Dec sunset |
|---|---:|---:|---:|---:|
| Akola | 06:54 | 17:47 | 06:55 | 17:48 |
| Aurangabad | 07:00 | 17:56 | 07:00 | 17:56 |
| Kolhapur | 06:58 | 18:06 | 06:59 | 18:07 |
| Mumbai | 07:08 | 18:08 | 07:09 | 18:08 |
| Nagpur | 06:47 | 17:38 | 06:48 | 17:39 |
| Nashik (IMD label: Nasik) | 07:06 | 18:02 | 07:07 | 18:02 |

Sources:
- Akola: https://packolkata.imd.gov.in/download/smrs/Akola.pdf
- Aurangabad: https://packolkata.imd.gov.in/download/smrs/Aurangabad.pdf
- Kolhapur: https://packolkata.imd.gov.in/download/smrs/Kolhapur.pdf
- Mumbai: https://packolkata.imd.gov.in/download/smrs/Mumbai.pdf
- Nagpur: https://packolkata.imd.gov.in/download/smrs/Nagpur.pdf
- Nasik: https://packolkata.imd.gov.in/download/smrs/Nasik.pdf

Pune is listed in the IMD station index, but is intentionally excluded from this fixture until its PDF rows are independently transcribed and checked. Do not fill Pune by copying a nearby city's values.

### Interpretation and limits

These values show why local solar events must be resolved for the selected city. They do not change the underlying geocentric Tithi transition instant. The fixture is only two days for six stations; it is a regression seed, not a full timetable or a production-ready data source.

Before runtime integration, complete Pune and desired Maharashtra station extraction, obtain 2027 references, add automated station/date tests, compare the app's solar provider against these fixtures, and obtain expert approval for observance rules. Solar-time validation alone does not certify ritual date selection.

## Architecture

Keep these data layers separate:

1. Station reference dataset: official IMD/PAC table values with source URL, station name, coordinates, coverage interval, edition, extraction timestamp and provenance.
2. City/location resolver: selected city/coordinates and timezone (India: Asia/Kolkata). If a city matches a supported IMD station, use it for validation/reference; do not silently map distant cities to a station.
3. Solar-event provider: sunrise/sunset for requested date/location. Return event timestamp, method, source class (imd_pac_reference or calculated_provider), uncertainty/precision and validation status.
4. Tithi engine: calculate Tithi start/end from the approved Sun/Moon ephemeris. These transition instants are not recalculated separately per city.
5. Panchang day resolver: compare Tithi intervals with the selected city's local sunrise and the next sunrise. Keep sunset, moonrise and other ritual reference windows available only for rules that explicitly require them.
6. Observance resolver: select a date only when the named observance and regional rule are approved and sourced.

## UI requirements

For supported Maharashtra locations, show:
- Sunrise and sunset in local Indian time, with selected city/date.
- Source label: IMD/PAC reference when directly sourced, or Calculated; cross-checked against IMD/PAC only when a documented validation exists.
- Tithi start/end as exact IST timestamps.
- Tithi at local sunrise and, separately, at sunset where useful.
- A short explanation of how the local sunrise interval relates to the Tithi.
- A clear reference unavailable state for dates outside official table coverage until a validated calculation source is available.

Do not use an arbitrary fixed 06:00 time as a sunrise substitute in Panchang display. Do not use sunset Tithi as a universal Purnima observance rule. The Purnima marker change on the feature branch is a prototype rule pending domain review and must not be generalized to all observances.

## Validation plan

- Parse and preserve official IMD PDF source tables; manually spot-check extracted rows against the rendered PDF.
- Unit-test station/date lookup boundaries, missing data, leap dates and year transitions.
- Compare sunrise and sunset outputs with IMD/PAC for each supported station, covering solstices, equinox periods and representative monthly dates.
- Set tolerance based on source precision (published to the minute); do not claim second-level accuracy against minute-rounded tables.
- Test the same Tithi transition instant against multiple Maharashtra cities: transition instant must remain identical, while local sunrise/sunset overlap can differ.
- Test Pune 23–24 Dec 2026 Purnima case as a regression fixture, with separately labelled Tithi interval, sunrise/sunset state, observance date and astronomical full-moon phase.
- Obtain Acharya/researcher review of observance selection before any ritual date automation is enabled.

## Initial release boundary

Phase 1: only the seven named Maharashtra IMD stations above, for dates with verified official reference data. Other Maharashtra cities remain supported only as explicit calculated-provider locations after validation, or show reference unavailable. No national rollout in this phase.

No production Panchang/Tithi algorithm, regional convention, festival dataset or main-site behavior is changed by this research plan.

## Follow-up publication check — 26 December 2026

A fresh check of IMD/PAC publication pages found the current **Rashtriya Panchang Saka Era 1948 / Kali Era 5126–27 (2026–2027 A.D.)**. Its official preface confirms that it contains daily astronomical/Panchang information and sunrise/sunset, moonrise/moonset timings for four metropolitan cities. The current online English edition identifies the four-city set as Chennai, Delhi, Kolkata and Mumbai. This gives an additional official Mumbai reference for 2026–27, but it does **not** provide a Pune-specific city table and must not be treated as a substitute for the Maharashtra station PDFs.

Official references:
- Current 2026–27 Rashtriya Panchang preface: https://packolkata.imd.gov.in/panchang/en/preface
- Current 2026–27 Rashtriya Panchang city timing pages: https://packolkata.imd.gov.in/panchang/en
- IMD description of the annual Indian Astronomical Ephemeris and its Part III sunrise/sunset and moonrise/moonset tables: https://mausam.imd.gov.in/responsive/indianAstronomicalEphemeris.php
- PAC publication description: https://packolkata.imd.gov.in/iae.php

### What this changes
- Add the 2026–27 Rashtriya Panchang as a second official comparison source for Mumbai, while recording its own central/reference methodology and the exact edition/page used.
- Continue to use the city-specific IMD/PAC station PDFs where available; retain Pune as a separate required station extraction.
- Investigate the 2027 Indian Astronomical Ephemeris / sunrise-sunset tables as the official route to full-year reference data. The publication description confirms the table section exists, but this check did not obtain or transcribe the 2027 volume's Pune rows. Do not mark 2027 coverage complete until the actual edition/table has been obtained and checked.
- Do not infer that the online Rashtriya Panchang's four-metro timings are the same as the local station PDF values; compare them as separate published reference series and document any convention/rounding differences.

The official publication pages establish the availability and scope of these references, not the correctness of any untranscribed daily values. No new solar-time values have been added to the machine-readable fixture in this follow-up.
