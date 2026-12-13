# Hora (होरा) — Separate Research Specification

**Project:** KalaDrishti IKS App  
**Workstream:** Member 4 — IKS Research  
**Status:** Revised research draft for project-lead and lead-developer review; Hora duration convention explicitly pending project decision  
**Branch:** `research/iks-gate1-revision`  
**Relationship to Panchang:** Hora is a supplementary time-division system; it is not one of the five canonical Panchang limbs.

## 1. Purpose and scope

This document records the traditional planetary Hora sequence, weekday lord, sunrise/sunset anchoring, duration models and reference examples. It is a domain-research document, not a final implementation contract.

A key finding is that sources do not describe the time partition in exactly the same way. The planetary order and weekday lord are well-attested, but the duration model must be explicitly selected by the project before the app presents Hora timings as authoritative.

## 2. Meaning of Hora

Hora (होरा) is a planetary time period, with one of the seven classical visible planets assigned as its lord (Hora-adhipati). In *Sripatipaddhati*, Hora is described as one twenty-fourth part of a day in one interpretation, and the text gives the recurring planetary lords and the relation between the first Hora and the weekday lord.

Do not confuse:
- **Kāla-Horā / planetary hour:** a time interval ruled by one of the seven planets.
- **Rāśi-Horā:** half of a zodiac sign (15°), a distinct astrological division.

The sources below discuss planetary Hora, not the 15° zodiacal Hora.

## 3. Planetary sequence

The recurring seven-planet sequence is:

**Sun → Venus → Mercury → Moon → Saturn → Jupiter → Mars → repeat**

The same cyclic order appears in *Sripatipaddhati* as Jupiter, Mars, Sun, Venus, Mercury, Moon, Saturn; rotating that cycle to begin with the Sun gives the sequence above.

| Hora order from Sunday | Planet | Sanskrit name |
|---:|---|---|
| 1 | Sun | Surya / Ravi |
| 2 | Venus | Shukra |
| 3 | Mercury | Budha |
| 4 | Moon | Chandra / Soma |
| 5 | Saturn | Shani |
| 6 | Jupiter | Guru / Brihaspati |
| 7 | Mars | Mangala / Kuja |

The seven-planet order repeats continuously. It does not restart at sunset.

## 4. First Hora and weekday lord

The first Hora beginning at the traditional day's sunrise belongs to that weekday's planetary ruler.

| Weekday (Vara) | First Hora lord |
|---|---|
| Sunday (Ravivara) | Sun |
| Monday (Somavara) | Moon |
| Tuesday (Mangalavara) | Mars |
| Wednesday (Budhavara) | Mercury |
| Thursday (Guruvara) | Jupiter |
| Friday (Shukravara) | Venus |
| Saturday (Shanivara) | Saturn |

This is the same relationship described in *Sripatipaddhati*: Sunday begins with Sun, followed by Venus, Mercury, Moon, Saturn, Jupiter and Mars; the 24th Hora is Mercury and the 25th, beginning the next weekday, is Moon.

## 5. Sunrise and sunset rules

For the commonly used sunrise-anchored daily Hora table:

1. The first Hora begins at local sunrise.
2. Its lord is the lord of the weekday (Vara) beginning at that sunrise.
3. The sequence proceeds in the fixed seven-planet order.
4. Sunset is a boundary between daytime and nighttime Hora blocks in the 12+12 model; it does **not** reset the planetary sequence.
5. The sequence continues through the night.
6. The first Hora at the next sunrise belongs to the next weekday's lord.

The sunrise-to-sunrise day is a traditional calendrical day. A civil date changes at midnight, so a Hora table may extend past midnight and into the following civil date before reaching the next sunrise.

Use local sunrise and sunset for the selected place and date. The next sunrise is needed to determine the full night interval. A city-independent Hora table is not appropriate when the method uses local solar day/night lengths.

## 6. Variable Hora duration — important convention distinction

Two time-partition descriptions are encountered and must not be silently mixed:

### A. Twelve daytime + twelve nighttime Horas

A widely used practical Panchang-calculator method divides:
- Sunrise to sunset into 12 equal daytime Horas.
- Sunset to the next sunrise into 12 equal nighttime Horas.

Let:
- (R) = local sunrise.
- (S) = local sunset.
- (R_1) = next local sunrise.

Then:
- Daytime Hora duration = ((S-R)/12).
- Nighttime Hora duration = ((R_1-S)/12).

These durations vary with season and latitude. Daytime Horas become longer when daylight is longer; nighttime Horas become longer when the night is longer. This is the variable-duration method illustrated by the ePanchang Hora calculator.

### B. The “one twenty-fourth part of a day” statement in *Sripatipaddhati*

**Exact source location:** V. Subrahmanya Sastri (trans.), *Sripatipaddhati*, revised and enlarged edition (1937), Chapter III, **Balādhyāya** (बलाध्यायः), printed p. 42 (PDF p. 56), in the translator's explanatory prose following the discussion of Varapa/Masapa and immediately before the material marked Sloka 16 on the next page.

**Exact English wording in the cited edition:**

> “The word Hora means an hour, i.e., 24th part of a day as well as half of a Rasi.”

This is the translator's English explanatory statement. In this passage the edition does **not** print a corresponding Sanskrit quotation or assign this statement its own śloka number. Therefore, there is no defensible “Sripatipaddhati verse X” or original Sanskrit wording to quote for this particular 1/24 statement from the cited passage. The earlier draft's shorthand description of it as a direct Sanskrit/textual definition of “1/24 of an Ahoratra” was too strong and is corrected here. The source's English wording says “a day”; it does not explicitly use the term *ahorātra* in this sentence.

**What the same passage does support:** it distinguishes two meanings of *Hora*—a time-related meaning described as one twenty-fourth part of a day, and the zodiacal meaning of half a Rāśi. It then gives the seven planetary lords in recurring order and explains the weekday-first-Hora relationship, including the 24th-Hora/25th-Hora succession. These statements are reported in the translator's prose on printed p. 42; they should not be recast as a verbatim Sanskrit verse.

**What remains interpretation:** reading “24th part of a day” as exactly 24 equal-duration intervals of one complete sunrise-to-next-sunrise *ahorātra* is a plausible literal mathematical operationalisation, but it adds assumptions not stated in that sentence. In particular, the passage does not explicitly define “day” as sunrise-to-next-sunrise, state that all 24 intervals must be equal in elapsed clock duration, specify sunrise/sunset as computational inputs, or provide a location-aware algorithm. Those are interpretive choices, not directly quoted source instructions.

These descriptions are not interchangeable and must not be presented as two wordings for the same calculation.

| Question | A. 12 daytime + 12 nighttime Horas | B. 1/24 of an Ahoratra |
|---|---|---|
| What is divided? | The daylight interval and the nighttime interval are divided separately. | The translator's wording says “a day”; equating that with the complete sunrise-to-next-sunrise Ahoratra is an interpretation. |
| Operational expression | Day Hora = (sunset − sunrise) / 12; night Hora = (next sunrise − sunset) / 12. | Ahoratra / 24 is a possible operationalisation only if “day” is taken to mean the complete day-night cycle and “24th part” is taken to imply equal elapsed intervals; neither assumption is fully specified in the passage. |
| Duration pattern | Day and night Hora lengths can differ from each other and change with season and latitude. | Equal elapsed duration for all 24 Horas follows only under the equal-24-part interpretation; the cited sentence itself does not explicitly state that rule. |
| What the cited example demonstrates | ePanchang publishes a table that can be reproduced by independently dividing daylight and night into 12 parts. | *Sripatipaddhati*'s translator states “24th part of a day” and gives the planetary sequence; the Ahoratra equivalence and equal-duration software model remain interpretations. |

**Important interpretation limit:** the edition directly supports the translator's English phrase “24th part of a day.” It does not provide a Sanskrit śloka for that sentence, explicitly identify the “day” as a sunrise-to-next-sunrise Ahoratra, or spell out equal elapsed durations and location-aware calculation steps. The equal-24-part/Ahoratra model is therefore an interpretation to be confirmed by the domain reviewer, not an established implementation rule.

The two models may yield different Hora boundary times even when they use the same sunrise, sunset and planetary order. In model A, the daylight and nighttime durations are normalized independently. In model B, the complete Ahoratra is the single quantity divided into 24 parts. They must therefore be tested as separate named conventions, not blended into a hybrid.

**Decision status: Pending Project Decision.** Before implementation, the project lead and domain reviewer must decide whether KalaDrishti follows model A, the translator's 1/24-of-a-day wording and its equal-24-part/Ahoratra interpretation, or supports more than one explicitly named profile. Neither model is an approved default. This document does not make that technical/product decision.

## 7. Worked validation examples

### Example 1 — Published Hora table: Chennai, Tuesday 2 June 2026

The ePanchang Hora calculator publishes the following example for Chennai:
- Sunrise: 05:46 IST.
- Sunset: 18:26 IST.
- First Hora: Mars, 05:46–06:49:19.
- Second Hora: Sun, 06:49:19–07:52:40.
- First nighttime Hora: Saturn, 18:26–19:22:39.
- The table continues through the night and into the following sunrise.

This output is consistent, to displayed-second rounding, with the 12+12 method:
- Daylight = 12 h 40 m; /12 = 1 h 03 m 20 s.
- Night = 11 h 20 m; /12 = 56 m 40 s.
- Tuesday begins with Mars; after 12 daytime lords, the 13th Hora at sunset is Saturn.
- The 25th Hora at the next sunrise is Mercury, the Wednesday lord.

This is an independent published calculator example, not an IMD-certified Hora reference. Use it as a reproduction test for that named method, not as proof that all traditions use the same duration model.

### Example 2 — Conditional derivation from the IMD Rashtriya Panchang: Sunday 13 December 2026

**Reference snapshot:** India Meteorological Department, Positional Astronomy Centre, *Rashtriya Panchang*, Saka Era 1948 / Kali Era 5126–27 (2026–27 A.D.), daily entry for Sunday 13 December 2026, accessed 13 December 2026. The daily page identifies the adopted Central Station as 82°30′ E, 23°11′ N (same latitude as Ujjain); its solar and phenomenon timings are in IST. The page reports Sunday, sunrise 06:33 IST and sunset 17:16 IST. [See the IMD daily entry and its explanatory notes in the Panchang specification references.]

If (and only if) the project later selects the 12+12 variable-duration model:
- Daylight = 10 h 43 m; daytime Hora = 53 m 35 s.
- Night = 13 h 17 m until the next sunrise; nighttime Hora = 1 h 06 m 25 s.
- First daytime Hora is Sun: 06:33–07:26:35 IST.
- Second daytime Hora is Venus: 07:26:35–08:20:10 IST.
- The 13th Hora begins at sunset with Jupiter; the planetary sequence is not restarted at sunset.
- The 25th Hora at Monday's next sunrise is Moon.

IMD publishes the weekday and solar times, not Hora intervals. The Hora intervals above are a transparent conditional derivation from the published solar times and the separately cited planetary sequence. They are not IMD-published values, an institutional Hora standard, or an approved KalaDrishti convention. The example uses the IMD adopted Central Station, not a Maharashtra city-specific sunrise/sunset.

## 8. IMD time notation and civil-date mapping

The IMD Rashtriya Panchang follows a sunrise-to-next-sunrise day for its daily entries. Its explanatory page explicitly states that timings continuing beyond midnight are printed as 25h, 26h, and so on, up to around 30h, to mean the corresponding hour on the following Gregorian civil date. Thus 24:00 denotes midnight, 25:00 denotes 01:00 next civil day, and 30:05 denotes 06:05 next civil day. These are elapsed clock-hour labels on the Panchang's sunrise-based day, not a clock that should be parsed as an hour value on the original civil date.

For the IMD entry dated 13 December 2026, Karana Bava ending at 30:05 therefore means 06:05 IST on 14 December 2026. The underlying Panchang-day entry remains the 13 December sunrise-based day until the next sunrise. A backend parser should retain both the source Panchang date and the resolved civil date/time; it must not reject 30 as an invalid hour or silently attach 06:05 to 13 December.

## 9. Research findings versus decisions still open

### Source-backed findings

- Hora is a planetary time division associated with one of seven classical planets.
- The weekday lord is the lord of the first Hora at sunrise in the sunrise-anchored convention.
- The recurring sequence can be written Sun, Venus, Mercury, Moon, Saturn, Jupiter, Mars.
- The sequence continues across sunset; the next day's first Hora belongs to the next weekday's ruler.
- Local sunrise/sunset matter for the commonly published variable-duration method.
- Sources differ in how they describe the duration of a Hora; this must be documented rather than hidden.

### Decisions requiring project-lead / lead-developer approval

- Whether KalaDrishti uses 12 equal daytime and 12 equal nighttime Horas, or another named convention.
- Which sunrise/sunset calculation and reference source are used.
- Whether the display covers a sunrise-to-next-sunrise traditional day, a civil date, or both.
- Whether the interface shows the current Hora only, all 24 intervals, or both.
- Whether the product presents Hora as informational timing only or makes any auspicious/inauspicious recommendation. Such recommendations need separate source and tradition review.
- How polar/high-latitude cases are handled when sunrise or sunset is absent or unusual.
- Rounding precision and whether boundaries are displayed to the second or minute.

No ephemeris, astronomy library, API, backend model, database, or code architecture is selected here.

## 10. Suggested acceptance tests

After the team approves a method, record expected values from the named reference and test:
1. All seven weekday first-Hora assignments.
2. The seven-planet sequence wraps correctly after Mars.
3. Hora 24 and Hora 25 cross to the next weekday's lord.
4. Sunset does not reset the planetary sequence.
5. Daytime and nighttime durations are independently calculated under the 12+12 model.
6. The sum of 12 daytime Horas equals sunrise-to-sunset exactly before display rounding.
7. The sum of 12 nighttime Horas equals sunset-to-next-sunrise exactly before display rounding.
8. The same civil date at two locations produces location-specific solar boundaries.
9. A Hora interval spanning midnight is assigned to the correct civil date while retaining the sunrise-based sequence.
10. Boundary instants are handled consistently (start inclusive, end exclusive is a possible software convention, but must be approved and documented).

## 11. References with page / section details

1. **V. Subrahmanya Sastri (trans.), *Sripatipaddhati*, revised and enlarged edition (1937), Chapter III, Balādhyāya (बलाध्यायः), printed p. 42 (PDF p. 56), translator's explanatory prose.** The English prose states: “The word Hora means an hour, i.e., 24th part of a day as well as half of a Rasi.” This is not presented there as a numbered Sanskrit śloka; no corresponding Sanskrit quotation or verse number is supplied for this sentence in the cited passage. The same prose gives the seven planetary lords and the 24th-/25th-Hora succession.  
   Digital scan: https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621321809Sripatipadhati.pdf#page=56

2. **Deepak Joshi, *Measurement of Time*, Vijnana Bharati, first edition (September 2020), Chapter 3 “Vāra (Weekday),” printed p. 8 (PDF page 20).** Explains the 24 Horas in an Ahoratra, the Hora lord at sunrise as Dinadhipati, and the relation between Hora and Vara. Treat as an educational secondary reference.  
   Digital copy: https://sifbahrain.com/wp-content/uploads/2022/09/SPC_2022_Measurement_of_Time.pdf#page=20

3. **ePanchang, “Horai Calculator,” Chennai example dated Tuesday 2 June 2026.** Published sunrise/sunset and complete Hora table; the displayed intervals provide a reproducible example of variable day/night duration and the continuing planetary sequence. Commercial calculator, used as a secondary cross-check rather than a classical authority.  
   https://www.epanchang.com/horai-calculator

4. **India Meteorological Department, Positional Astronomy Centre, *Rashtriya Panchang*, Saka Era 1948 / Kali Era 5126–27 (2026–27 A.D.), daily entry for 13 December 2026; accessed 13 December 2026.** The live daily entry gives Sunday, sunrise 06:33 IST, sunset 17:16 IST and Karana Bava ending 30:05. The IMD explanatory page identifies the adopted Central Station as 82°30′ E, 23°11′ N and explains the beyond-midnight notation. The page supplies no Hora intervals; the Hora example in this document is derived conditionally.  
   Daily entry: https://packolkata.imd.gov.in/panchang/en  
   Explanatory notes: https://packolkata.imd.gov.in/panchang/en/explanation  
   Edition preface: https://packolkata.imd.gov.in/panchang/en/preface

5. **S. K. Chatterjee, “Indian Calendars,” in *Indian Astronomy: A Source-Book* / conference proceedings, pp. 92–95, especially printed pp. 93–95.** Describes Amānta month reckoning, the use of sunrise for the tithi day number, Maharashtra among Amānta states, Pūrṇimānta month reckoning, and Śālivāhana Śaka use in Amānta states other than Gujarat.  
   https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0661941482297D73847158FD39140765/S0252921100105901a.pdf

6. **Robert Sewell and Śankara Bālkrishna Dīkshit, *The Indian Calendar* (1896), Part I, Article 13, printed pp. 4–5; Article 51, printed p. 31; Table II, Part I, printed p. ciii.** Explains Amānta and Pūrṇimānta month endings and their fortnight/month-name correspondence.  
   https://ignca.gov.in/Asi_data/34958.pdf

## 12. Handoff status

Hora research has been added as a separate draft. Two duration descriptions remain documented without selecting one. The *Sripatipaddhati* 1/24 wording is correctly attributed to the translator's explanatory prose in Chapter III, Balādhyāya, printed p. 42; the cited passage does not supply a Sanskrit verse number or Sanskrit quotation for that statement. The equal-24-part Ahoratra model is explicitly marked as an interpretation, not a directly specified algorithm. The ePanchang example is a secondary calculator reproduction; the IMD example is a conditional derivation from the 2026–27 edition's adopted Central Station solar times. IMD does not publish Hora intervals. The project has not selected a KalaDrishti Hora duration convention. **Status: Pending Project Decision.** Neither the 12+12 variable day/night method nor the equal-24-part Ahoratra interpretation is approved as the implementation default.

**Next gate:** project lead and lead developer review the Hora duration convention, sunrise/sunset source, and desired product scope. Do not implement or merge based solely on this research draft.
