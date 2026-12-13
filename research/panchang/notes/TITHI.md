# Tithi (तिथि) — Research Notes

**Project:** KalaDrishti IKS App  
**Research Area:** Panchang  
**Status:** Revised draft for review

## 1. Meaning of Tithi

A Tithi is a lunar day in the traditional Hindu lunisolar calendar.

It is determined by the changing angular separation between the Sun and Moon.

Unlike a Gregorian day, which has a fixed duration of 24 hours, a Tithi has a variable duration.

Every 12° increase in the Moon's angular distance from the Sun represents one Tithi.

A complete 360° cycle is divided into 30 Tithis.

**360° ÷ 12° = 30 Tithis.**

A lunar month lasts approximately 29.5 solar days.

## 2. The 15 Tithi Names

| Number | Tithi |
|---:|---|
| 1 | Pratipada |
| 2 | Dvitiya |
| 3 | Tritiya |
| 4 | Chaturthi |
| 5 | Panchami |
| 6 | Shashthi |
| 7 | Saptami |
| 8 | Ashtami |
| 9 | Navami |
| 10 | Dashami |
| 11 | Ekadashi |
| 12 | Dwadashi |
| 13 | Trayodashi |
| 14 | Chaturdashi |
| 15 | Purnima / Amavasya |

The first 14 Tithis occur in both Pakshas.

The fifteenth is:
- Purnima at the end of Shukla Paksha.
- Amavasya at the end of Krishna Paksha.

## 3. Shukla Paksha and Krishna Paksha

### Shukla Paksha (Bright Fortnight)

- Begins after Amavasya.
- The illuminated portion of the Moon generally increases.
- Continues until Purnima.

### Krishna Paksha (Dark Fortnight)

- Begins after Purnima.
- The illuminated portion of the Moon generally decreases.
- Continues until Amavasya.

Each Paksha contains 15 Tithis.

## 4. Astronomical Calculation

Tithi is calculated using the geocentric ecliptic longitudes of the Sun and Moon, measured in the same reference frame.

Let:
- **Lm** = Moon's longitude.
- **Ls** = Sun's longitude.

First calculate their angular difference:

`D = (Lm − Ls) mod 360°`

Then:

`Tithi Number = floor(D ÷ 12°) + 1`

### Example

Suppose the angular difference is 37°.

`37° ÷ 12° = 3.0833`

Three complete intervals have passed.

Therefore, the fourth Tithi, Chaturthi, is currently active.

This is the basic astronomical definition.

## 5. Why Tithi Doesn't Change at Midnight

A Gregorian date changes at midnight.

A Tithi changes when the angular separation between the Sun and Moon crosses the next 12° boundary.

Because the relative apparent speed of the Sun and Moon changes, the time required to complete one Tithi also varies.

Therefore:
- A Tithi can begin during the morning.
- It can end during the afternoon.
- It can begin or end during the night.

A Tithi is not fixed at 24 hours.

In traditional Panchang practice, the Tithi present at local sunrise is commonly used to identify that sunrise-based calendar day.

## 6. Vriddhi and Kshaya Tithi

### Vriddhi Tithi (Repeated Tithi)

The same Tithi is present at sunrise on two consecutive days because its interval spans both sunrises.

### Kshaya Tithi (Omitted Tithi)

A Tithi begins after one sunrise and ends before the next sunrise.

As a result, it is not present at either sunrise.

These classifications describe the relationship between astronomical Tithi intervals and consecutive local sunrises.

The astronomical sequence itself does not repeat or disappear.

## 7. Traditional and Cultural Significance

Tithi is important in traditional Indian calendrical practices.

It is used for:
1. Identifying lunar days.
2. Determining festival dates.
3. Observing vrata (fasting).
4. Organising religious ceremonies.
5. Understanding the traditional lunar calendar.

However, Tithi alone does not determine every festival date.

Different observances may consider:
- Local sunrise.
- Specific daytime or nighttime periods.
- Ritual timings.
- Regional traditions.

Therefore, festival calculations require separate research into their traditional rules.

## 8. Regional Differences

The astronomical definition of Tithi is broadly shared, but calendar conventions can differ.

### Amanta System

The lunar month ends at Amavasya.

### Purnimanta System

The lunar month ends at Purnima.

These systems can assign different month names to the same Krishna Paksha.

Other differences can arise from:
- Local sunrise timings.
- Regional festival-observance traditions.
- Astronomical calculation conventions.
- Rounding and time standards.

The IMD Rashtriya Panchang provides a useful national reference, but it does not mean every regional Panchang follows identical conventions.

## 9. Relevance to KalaDrishti

The following findings are important for accurate Panchang information:

- Tithi is based on a 12° angular interval.
- Tithi is not a fixed 24-hour period.
- Tithi boundaries are astronomical events.
- Sunrise is important when assigning Tithis to traditional calendar days.
- Vriddhi and Kshaya depend on consecutive sunrises.
- Festival dates require additional traditional rules.
- Regional month conventions should be acknowledged.

These findings are research guidance, not final technical implementation decisions.

## 10. References

### Primary sources

1. **India Meteorological Department — Rashtriya Panchang, Details of the Panchang.**  
   https://packolkata.imd.gov.in/panchang/en/explanation

2. **IMD — Rashtriya Panchang Preface.**  
   https://packolkata.imd.gov.in/panchang/ta/preface

3. **IMD — Rashtriya Panchang.**  
   https://mausam.imd.gov.in/responsive/rashtriyPanchang.php

### Additional academic references

4. **Indira Gandhi National Centre for the Arts — The Indian Calendar.**  
   https://ignca.gov.in/Asi_data/34958.pdf

5. **Cambridge University — Indian Calendars.**  
   https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0661941482297D73847158FD39140765/S0252921100105901a.pdf/indian_calendars.pdf

## 11. Verification Notes

- Verify the 12° definition directly against the IMD explanation.
- Do not treat popular estimates of Tithi duration as strict universal limits.
- Verify Vriddhi and Kshaya terminology against authoritative Panchang references.
- Add exact printed page numbers to the IGNCA reference after checking the downloaded PDF.
- Research regional festival-observance rules separately.

## 12. Submission Status

Tithi research has been revised to include its meaning, names, astronomical calculation, sunrise conventions, traditional significance and regional differences.

This document is a research draft awaiting project-lead review.
