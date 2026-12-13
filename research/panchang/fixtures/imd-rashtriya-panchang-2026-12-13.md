# IMD Rashtriya Panchang validation fixture — 13 December 2026

**Fixture type:** Manual transcription of the live IMD daily-entry page for reproducible research comparison.  
**Archive limitation:** This file is not an archived official PDF or screenshot. The source page is dynamic; the values below were transcribed into this repository with provenance so later changes to the live page do not silently change this test fixture.

## Source provenance

- **Institution:** India Meteorological Department (IMD), Positional Astronomy Centre, Kolkata.
- **Publication:** *Rashtriya Panchang*, Saka Era 1948 / Kali Era 5126–27 (2026–27 A.D.).
- **Source Panchang entry:** Sunday, 13 December 2026.
- **Adopted Central Station:** 82°30′ E, 23°11′ N (same latitude as Ujjain).
- **Time basis:** Indian Standard Time (IST).
- **Daily entry:** https://packolkata.imd.gov.in/panchang/en
- **Explanatory notes:** https://packolkata.imd.gov.in/panchang/en/explanation
- **Edition preface:** https://packolkata.imd.gov.in/panchang/en/preface
- **Transcription date recorded in research:** 13 December 2026.

## Transcribed values

| Field | Published value |
|---|---|
| Vara | Sunday |
| Tithi | (Margasirsa Sukla) Chaturthi ending 16:48 IST |
| Nakshatra | Sravana ahoratra |
| Yoga | Dhruva ending 12:15 IST |
| Karana | Vishti ending 16:48; then Bava ending 30:05 |
| Sunrise | 06:33 IST |
| Sunset | 17:16 IST |

## Beyond-midnight resolution

The IMD explanation states that times beyond midnight may be represented as 25h, 26h and so on within the sunrise-to-next-sunrise Panchang day.

- Source notation: `30:05`
- Resolved civil timestamp: **06:05 IST on 14 December 2026**
- Source Panchang date retained: **13 December 2026**
- Interpretation: Bava's ending belongs to the 13 December sunrise-based entry because the next sunrise has not yet occurred.

A parser or fixture consumer must retain both the source Panchang date and the resolved civil timestamp. It must not reject hour value 30 as an invalid clock time or attach 06:05 to 13 December.

## Validation cautions

1. The sunrise and sunset values are for the IMD adopted Central Station, not Pune or Mumbai.
2. The Tithi/Nakshatra/Yoga/Karana ending moments are reported by IMD in IST as geocentric event times; do not apply a local-city correction to those ending instants.
3. This fixture validates transcription and date-resolution behavior only. It does not select the project's permanent reference edition, station, calendar profile, or display convention.
4. Do not treat this fixture as an IMD-published Hora reference. Any Hora intervals derived from these solar times remain conditional on a separately approved Hora convention.

## Current Tithi versus Udaya Tithi validation

This entry also supplies a regression case for separating the Tithi active at an arbitrary instant from the Tithi assigned to the sunrise-based Panchang day.

| Check | Expected value |
|---|---|
| Source Panchang date | Sunday, 13 December 2026 |
| Udaya Tithi (Tithi at sunrise) | Chaturthi |
| Published Chaturthi ending / transition | Approximately 16:48 IST |
| Query instant | 17:21 IST on 13 December 2026 |
| Current Tithi at query instant | Panchami |
| Udaya Tithi label for the 13 December sunrise-based day | Chaturthi |
| Elapsed time after the published transition | 33 minutes |

**Expected interpretation:** Chaturthi is the Udaya Tithi for the day's sunrise-based entry, but it is no longer the Current Tithi at 17:21 IST. Panchami has already begun. A UI that shows Chaturthi as the current Tithi, especially with around nine hours remaining, fails this validation. Chaturthi may still be displayed if it is explicitly labelled “Udaya Tithi” or “Tithi at sunrise.”

The expected transition time is approximately 16:48 IST as reported by the IMD daily entry. Preserve that source precision; this test does not establish a general rounding tolerance or endorse a calculation method. It is a reference comparison for this date/time only.
