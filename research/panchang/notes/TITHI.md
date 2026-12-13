# Tithi (तिथि) — Research Notes

**Project:** KalaDrishti IKS App  
**Research Area:** Panchang  
**Status:** Revised draft for review  
**Branch:** `research/iks-gate1-revision`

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
| 15 | Purnima (Shukla Paksha) / Amavasya (Krishna Paksha) |

The first 14 Tithis occur in both Pakshas.

The fifteenth ordinal Tithi within each Paksha is:
- Purnima at the end of Shukla Paksha (Paksha ordinal 15; full-month sequence position 15).
- Amavasya at the end of Krishna Paksha (Paksha ordinal 15; commonly numbered 30 in the full 30-Tithi lunar-month sequence).

**Numbering convention:** the table above lists the 15 ordinal names within a Paksha; it does not imply that Purnima and Amavasya share full-month index 15. IMD's 2026–27 name table lists Purnima as 15 and Amavasya as 30. Sewell and Dīkshit, Article 29, printed p. 13, explain the historical numbering distinction, including the Purnimanta context. Keep Paksha-relative ordinal and full-month sequence index as separate concepts in any data model or display.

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

## 5.1 Current Tithi versus Udaya Tithi

### Current Tithi versus Udaya Tithi (sunrise Tithi)

These labels answer different questions and must not be substituted for one another:

- **Current Tithi:** the Tithi whose astronomical interval contains the queried instant. It changes at the actual Tithi boundary, which can occur at any time of day or night.
- **Udaya Tithi (sunrise Tithi):** the Tithi present at the selected location's sunrise. It is the traditional daily Panchang assignment for that sunrise-based calendar day. It remains the day's Udaya Tithi label even if another Tithi begins later that day.

A display may show both, but it must label them clearly. Showing Udaya Tithi as though it were the Tithi active “now” creates a stale current-state result after an intraday boundary. Conversely, updating the daily Udaya Tithi label at every intraday transition would conflate the sunrise assignment with the live astronomical state.

**Recorded validation case — 13 December 2026:**
- IMD Rashtriya Panchang daily entry reports Chaturthi ending at approximately **16:48 IST**.
- At **17:21 IST**, the expected **Current Tithi is Panchami**; Chaturthi has already ended.
- The expected **Udaya Tithi for the 13 December sunrise-based Panchang day remains Chaturthi**.
- The transition expected by this reference is approximately **16:48 IST**. At 17:21, 33 minutes have elapsed since that published boundary.
- A prototype that still reports Current Tithi as Chaturthi with roughly nine hours remaining fails this case. It may show Chaturthi only when explicitly identifying it as the day's Udaya Tithi, not as the current Tithi.

This is a reference-based validation expectation, not approval of a particular ephemeris, calculation engine, rounding policy, location profile, or general implementation rule. The IMD entry's ending instant is geocentric and stated in IST; retain the source precision/approximation when comparing outputs.
 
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

## 10. References and source details

### Primary institutional reference

1. **India Meteorological Department (IMD), Positional Astronomy Centre, *Rashtriya Panchang*, “Details of the Panchang” (online explanation for Saka Era 1948 / Kali Era 5126–27, 2026–27 A.D.).** Under “Details of the Panchang,” IMD defines Tithi as the interval in which the Moon gains 12° (or an integral multiple) in longitude on the Sun; it also states that the Panchang day is reckoned sunrise-to-sunrise at the adopted Central Station and that Tithi ending moments are geocentric and given in IST. This is an online explanatory section, so no printed page number is assigned.
   https://packolkata.imd.gov.in/panchang/en/explanation

2. **IMD, *Rashtriya Panchang*, “Names of Tithis, Nakshatras, Yogas, Karanas and Rasis,” Saka Era 1948 (2026–27 A.D.), printed page xiv.** Use this table to verify the official Sanskrit name spellings and ordering; it is a name-list cross-check, not the source for the astronomical definition.
   https://packolkata.imd.gov.in/panchang/en/tithi-nakshatra

3. **IMD, *Rashtriya Panchang* Preface, Saka Era 1948 (2026–27 A.D.).** Confirms the edition/year and the Positional Astronomy Centre, Kolkata as the preparing institution.
   https://packolkata.imd.gov.in/panchang/en/preface

### Academic and historical references

4. **Robert Sewell and Śankara Bālkrishna Dīkshit, *The Indian Calendar* (1896), Part I, “The Hindu Calendar,” Article 7, “The tithi, amāvasyā, pūrṇimā,” printed p. 3 (digitized PDF page 20).** Defines Tithi as the time taken for the Moon to increase its angular distance from the Sun by 12°, explains the 30-Tithi synodic cycle and notes that Tithi duration varies because the apparent motions of the Sun and Moon vary.
   https://ignca.gov.in/Asi_data/34958.pdf#page=20

5. **Sewell and Dīkshit, *The Indian Calendar* (1896), Article 29, “Pañchāṅgs, tithis,” printed p. 13.** Discusses Tithi naming/numbering and notes that Amāvasyā is generally numbered 30 in the full lunar-month sequence, although it is the fifteenth Tithi of Krishna Paksha (and is treated as the 15th in the Purnimanta fortnight-relative context). This supports distinguishing Paksha ordinal from full-month index.
   https://ignca.gov.in/Asi_data/34958.pdf

6. **Sewell and Dīkshit, *The Indian Calendar* (1896), Article 31, “Correspondence of tithis and solar days,” printed p. 16; Article 32, “Adhika and kshaya tithis,” printed pp. 17–18; and Article 34, “Variation on account of longitude,” printed p. 18.** Article 31 discusses the relationship between Tithis and civil/sunrise days; Article 32 defines an expunged Tithi as one on which the Sun does not rise and a repeated Tithi as one on which the Sun rises twice; Article 34 distinguishes the location-independent astronomical ending instant from location-dependent sunrise.
   https://ignca.gov.in/Asi_data/34958.pdf

7. **S. K. Chatterjee, “Indian Calendars,” in *Indian Astronomy: A Source-Book*, printed pp. 93–94 (PDF pages 3–4 of the chapter extract).** Printed p. 93 defines Tithi as the Moon successively gaining 12° over the Sun, gives 30 Tithis per lunar month and explains that the lunar day number is based on the Tithi current at sunrise. It also discusses repeated/omitted sunrise assignments and the variable duration of Tithis.
   https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0661941482297D73847158FD39140765/S0252921100105901a.pdf/indian_calendars.pdf#page=3

## 11. Completed verification notes

- **12° definition and 30-part cycle — verified.** IMD’s “Details of the Panchang” section states the 12° longitude gain; Sewell and Dīkshit, Article 7, printed p. 3, independently describes the 12° increase and 30 Tithis in a 360° synodic cycle; Chatterjee, printed p. 93, gives the same definition. The implementation expression `D = (Lm − Ls) mod 360°`, followed by `floor(D / 12°) + 1`, is the mathematical form of that definition when both longitudes are expressed in the same frame.

- **Sunrise assignment — verified.** Chatterjee, printed p. 93, states that the lunar month day number is based on the ordinal Tithi current at sunrise. Sewell and Dīkshit, Article 31, printed p. 16, explains the correspondence between Tithi and solar/civil days. This is a traditional day-label convention; it does not move the astronomical Tithi boundary.

- **Vriddhi and Kshaya — verified.** Sewell and Dīkshit, Article 32, printed pp. 17–18, defines a Tithi on which the Sun does not rise as expunged (*kshaya*) and a Tithi on which the Sun rises twice as repeated (*vriddhi*). These terms describe sunrise/civil-day assignment, not a missing or repeated segment in the continuous angular sequence.

- **Geographic distinction — verified.** IMD states that Tithi ending moments are geocentric and given in IST, while sunrise is tied to the adopted station; Sewell and Dīkshit, Article 34, printed p. 18, likewise distinguishes the common astronomical ending instant from locally varying sunrise. Thus the instant of a Tithi boundary is not shifted by changing the observer's city, although the Tithi assigned to a sunrise-based local day can differ.

- **Duration — verified as variable, not as a universal fixed-hour rule.** Sewell and Dīkshit, Article 7, printed p. 3, explicitly notes varying apparent solar and lunar motion and consequent variation in Tithi length. Chatterjee, printed p. 93, gives a historical calculated range, but this draft deliberately does not turn that range into a universal limit or a product validation threshold.

- **Names — cross-checked.** The 15-name sequence is checked against the IMD 2026–27 name table (printed p. xiv) and the historical list in Sewell and Dīkshit, Article 29, printed p. 13. Regional transliterations may vary; the app's chosen display language and spelling profile remain a product decision.

- **Festival rules — deliberately not inferred.** The cited sources establish the astronomical Tithi and sunrise-day relationship; they do not provide a complete rule set for every regional festival. Festival observance remains a separate research task.

## 12. Submission Status

Tithi research has been revised to include its meaning, names, astronomical calculation, sunrise conventions, traditional significance and regional differences.

This document is a research draft awaiting project-lead review.
