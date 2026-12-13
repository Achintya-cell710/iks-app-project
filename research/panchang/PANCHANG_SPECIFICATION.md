# Panchang Specification — IKS Research Handoff

**Project:** KalaDrishti IKS App  
**Workstream:** Member 4 — IKS Research  
**Status:** Research draft for project-lead and lead-developer review  
**Branch:** `feature/backend-setup`

## 1. Purpose and scope

This document records the domain definitions and calculation principles for the five Panchang limbs: Tithi, Vara, Nakshatra, Yoga and Karana. It is intended to help the lead developer understand the calendar concepts and identify decisions that must be agreed before user-facing Panchang calculations are treated as authoritative.

This is a research handoff, not an implementation specification. It does not select a programming library, ephemeris, database, API design, or final regional convention.

## 2. Panchang overview

Panchang (pañcāṅga, “five limbs”) traditionally consists of five time-related elements. The IMD Rashtriya Panchang lists them as Vara, Tithi, Nakshatra, Yoga and Karana. It also publishes astronomical information including sunrise/sunset, moonrise/moonset and Nirayana longitudes. [1][2]

| Limb | What it describes | Main astronomical/calendar basis |
|---|---|---|
| Tithi | Lunar day | Angular separation of Moon and Sun; 12° divisions |
| Vara | Weekday | Seven-day weekday cycle; traditional day commonly sunrise-to-sunrise |
| Nakshatra | Lunar mansion occupied by the Moon | Moon's sidereal longitude; 27 divisions of 13°20′ |
| Yoga | One of 27 yoga divisions | Sum of Sun and Moon sidereal longitudes; 13°20′ divisions |
| Karana | Half of a Tithi | Moon–Sun angular separation; 6° divisions |

## 3. Tithi (तिथि) — lunar day

A Tithi is one of 30 divisions of the Moon's synodic cycle relative to the Sun. Each Tithi corresponds to a 12° increase in the Moon's angular distance from the Sun. A Tithi has variable duration and does not begin at civil midnight.

Let:
- `M` = geocentric ecliptic longitude of the Moon.
- `S` = geocentric ecliptic longitude of the Sun.
- Both longitudes must use the same reference frame and epoch.

`D = (M - S) mod 360°`

`Tithi index = floor(D / 12°) + 1`  (1–30)

Indices 1–15 form Shukla Paksha, ending with Purnima; indices 16–30 form Krishna Paksha, ending with Amavasya. The familiar 15 names repeat in both fortnights, with Purnima and Amavasya as the respective final Tithis.

The Tithi present at local sunrise is commonly used as the day's Panchang Tithi. A Tithi may begin or end between sunrises. Vriddhi (repeated at consecutive sunrises) and Kshaya (not present at either of two consecutive sunrises) describe sunrise assignment, not a change to the underlying continuous astronomical sequence.

Amanta months end at new moon; Purnimanta months end at full moon. This changes month naming across parts of the waning fortnight, not the underlying Tithi sequence. Festival observance needs separate rules and cannot be derived from Tithi alone.

**Research note:** The detailed Tithi draft is separately recorded at `research/panchang/notes/TITHI.md`.

## 4. Vara (वार) — weekday

Vara is the seven-day weekday cycle. The conventional Sanskrit weekday names and common equivalents are:

| Order | Sanskrit name | Common English day |
|---:|---|---|
| 1 | Ravivara / Adityavara | Sunday |
| 2 | Somavara | Monday |
| 3 | Mangalavara | Tuesday |
| 4 | Budhavara | Wednesday |
| 5 | Guruvara / Brihaspativara | Thursday |
| 6 | Shukravara | Friday |
| 7 | Shanivara | Saturday |

The historical Indian-calendar reference *The Indian Calendar* states that a Vara begins at sunrise. Accordingly, in the traditional sunrise-based convention, the weekday assigned to a Panchang day is the weekday at the local sunrise, and the traditional day runs to the next sunrise. This is distinct from the Gregorian civil date, which changes at midnight.

**Calendar convention to expose:** A digital product may show both the civil date/weekday and the sunrise-based Panchang Vara where needed. Do not silently assume these are identical for times between midnight and sunrise.

Vara is not calculated from the Moon's longitude. It is determined by the seven-day weekday sequence, anchored to the chosen calendar convention and local sunrise.

## 5. Nakshatra (नक्षत्र) — lunar mansion

In the standard 27-Nakshatra division used in the IMD explanation, the 360° sidereal zodiac is divided into 27 equal segments:

`360° / 27 = 13°20′`

Let `M_sid` be the Moon's Nirayana (sidereal) ecliptic longitude, normalised to 0°–360°, with the selected sidereal zero point. Then:

`Nakshatra index = floor(M_sid / 13°20′) + 1`  (1–27)

Each Nakshatra is further divided into four Padas (quarters), each 3°20′:

`Pada index = floor((M_sid mod 13°20′) / 3°20′) + 1`  (1–4)

The 27 names, following the IMD Rashtriya Panchang list, are:

1. Ashvini
2. Bharani
3. Krittika
4. Rohini
5. Mrigashiras
6. Ardra
7. Punarvasu
8. Pushya
9. Ashlesha
10. Magha
11. Purva Phalguni
12. Uttara Phalguni
13. Hasta
14. Chitra
15. Svati
16. Vishakha
17. Anuradha
18. Jyeshtha
19. Mula
20. Purva Ashadha
21. Uttara Ashadha
22. Shravana
23. Dhanishtha
24. Shatabhishaj
25. Purva Bhadrapada
26. Uttara Bhadrapada
27. Revati

**Important distinction:** Nakshatra is based on the Moon's sidereal longitude, not simply its tropical longitude. The sidereal reference/ayanamsha must therefore be declared. The equal 27-part division is the convention used in the cited IMD description; other historical or interpretive star-group systems may require separate treatment.

The Moon's Nakshatra changes when its sidereal longitude crosses a segment boundary. The Nakshatra at sunrise is commonly shown as the day's Panchang Nakshatra, but the exact transition time should also be available if the interface intends to show changes during the day.

## 6. Yoga (योग) — Sun–Moon sum division

Panchang Yoga is one of 27 divisions calculated from the sum of the Sun's and Moon's Nirayana (sidereal) longitudes. It is not the same thing as a general modern yoga practice or a separately defined “auspicious yoga” combination.

Each Yoga segment is 13°20′:

`Y = (S_sid + M_sid) mod 360°`

`Yoga index = floor(Y / 13°20′) + 1`  (1–27)

The 27 Yoga names, following the IMD list, are:

1. Vishkumbha
2. Priti
3. Ayushman
4. Saubhagya
5. Shobhana
6. Atiganda
7. Sukarma
8. Dhriti
9. Shula
10. Ganda
11. Vriddhi
12. Dhruva
13. Vyaghata
14. Harshana
15. Vajra
16. Siddhi
17. Vyatipata
18. Variyana
19. Parigha
20. Shiva
21. Siddha
22. Sadhya
23. Shubha
24. Shukla
25. Brahma
26. Indra
27. Vaidhriti

The Yoga changes when the sum of the two sidereal longitudes crosses the next 13°20′ boundary. The sunrise Yoga is commonly used for the daily Panchang label; a time-aware display may also show the next transition.

## 7. Karana (करण) — half-Tithi

A Karana is half of a Tithi. Since a Tithi spans 12° of Moon–Sun elongation, one Karana spans 6°. There are 60 half-Tithi intervals in a complete lunar month but only 11 distinct Karana names: seven movable (chara) and four fixed (sthira).

Let `D = (M - S) mod 360°`, using the same consistent longitude basis for both bodies.

`Karana position = floor(D / 6°) + 1`  (1–60)

The sequence is not a simple cycle of all eleven names. Its conventional mapping is:

- Position 1 (first half of Shukla Pratipada): Kimstughna.
- Positions 2–57: the seven movable Karanas repeat in this order eight times: Bava, Balava, Kaulava, Taitila, Gara (also Garaja), Vanija, Vishti.
- Position 58: Shakuni.
- Position 59: Chatushpada.
- Position 60: Naga.

The four fixed Karanas are Kimstughna, Shakuni, Chatushpada and Naga. The seven movable Karanas are Bava, Balava, Kaulava, Taitila, Gara, Vanija and Vishti. Vishti is also commonly called Bhadra.

Because each Karana is half a Tithi, a Panchang day can contain more than one Karana transition. A product that shows only the Karana present at sunrise should label it as such; if it promises a complete daily timeline, it must include every Karana interval intersecting that local sunrise-to-sunrise day.

## 8. Shared calendar conventions and regional variation

The astronomical boundaries and the daily calendar label are different concepts:

- The angular boundary event (Tithi, Nakshatra, Yoga or Karana change) is an instant.
- A daily Panchang label commonly reports the element present at local sunrise.
- The sunrise instant depends on geographic location and the chosen sunrise definition.
- Local time zone and daylight-saving rules (where applicable) are required to display the instant correctly.
- Month naming can differ between Amanta and Purnimanta systems.
- Festival observance can depend on a specified ritual period, local sunrise/sunset, nighttime, and regional or sampradaya rules. It must not be inferred from a generic daily Tithi label alone.

The IMD Rashtriya Panchang is a useful national reference, but its stated aim of harmonising regional calendar practices does not imply that every regional Panchang or observance tradition is identical.

## 9. Research-to-development implications

The lead developer should review and explicitly decide/document the following before describing the app's output as authoritative:

1. **Reference frame:** which ephemeris and coordinate convention provide the Sun/Moon longitudes; whether positions are geocentric and apparent or another documented standard.
2. **Ayanamsha:** the sidereal reference used for Nakshatra and Yoga (and any Rashi-related outputs). IMD's published values should be used as a validation reference, not assumed to be interchangeable with every regional Panchang.
3. **Tithi/Karana basis:** use a consistent Sun–Moon elongation. Because both longitudes are shifted by the same ayanamsha, the common offset cancels in their difference; the calculation convention still needs to be stated.
4. **Location and sunrise:** latitude, longitude, time zone, date handling, elevation/refraction conventions if relevant, and the definition/source of sunrise.
5. **Daily display rule:** explicitly state whether each limb shown is the one at sunrise, current instant, or both. Provide end times where useful.
6. **Boundary handling:** test exact segment boundaries, wrap-around at 360°, intervals spanning sunrise, multiple transitions in one civil/sunrise day, and date/time-zone edges.
7. **Regional profile:** decide whether the MVP supports one declared reference convention or user-selectable regional traditions. Do not mix rules silently.
8. **Festival rules:** keep festival determination separate from the five raw Panchang element calculations; research each observance's rule independently.
9. **Validation:** compare representative dates and transition times against the IMD Rashtriya Panchang for the same year, reference location, time basis and convention. Record expected differences rather than forcing false agreement.

The repository context notes that pure index functions for Tithi, Nakshatra, Yoga and Karana positions already exist. Their presence does not mean astronomical positions, sunrise-aware daily service, regional rules or full Karana-name mapping are complete or validated.

## 10. Suggested validation cases

The backend lead should select actual dates and locations from the printed/digital IMD Rashtriya Panchang and record the reference edition/page or daily entry. At minimum, test:

- A Tithi boundary just before and just after local sunrise.
- A Vriddhi Tithi and a Kshaya Tithi.
- A Nakshatra transition during the local day and a Pada boundary.
- A Yoga transition near the 360° wrap-around.
- Karana positions 1, 2, 57, 58, 59 and 60, plus a movable-Karana cycle transition.
- A date where two or three Karanas occur during one sunrise-to-sunrise day.
- The same instant rendered for two locations with different sunrise times: astronomical boundary instants should remain the same, while sunrise-based daily labels may differ.
- An Amanta/Purnimanta month-label comparison for a waning-fortnight date.

Do not invent expected timestamps. Capture them from the selected reference edition after fixing the comparison location and conventions.

## 11. References

**Primary institutional reference**

1. India Meteorological Department, Positional Astronomy Centre, *Rashtriya Panchang*, “Details of the Panchang” — definitions of Tithi, Nakshatra, Yoga and Karana, and list of Panchang elements.  
   https://packolkata.imd.gov.in/panchang/en/explanation

2. India Meteorological Department, *Rashtriya Panchang*, “Names of Tithis, Nakshatras, Yogas, Karanas and Rasis” — official published spellings/lists for the 2026–27 edition.  
   https://packolkata.imd.gov.in/panchang/en/tithi-nakshatra

3. India Meteorological Department, *Rashtriya Panchang* preface — publication purpose, languages, Positional Astronomy Centre and computational basis.  
   https://packolkata.imd.gov.in/panchang/en/preface

4. India Meteorological Department, Rashtriya Panchang overview.  
   https://mausam.imd.gov.in/responsive/rashtriyPanchang.php

**Academic / historical references**

5. Neeraj Dhanraj Bokde et al., “VedicDateTime: An R package to implement Vedic calendar system,” *Multimedia Tools and Applications* 83 (2024), published online 19 September 2023. DOI: 10.1007/s11042-023-16553-w. Useful modern academic overview of the five elements, sidereal Nakshatra/Yoga, and Karana as half-Tithi.  
   https://link.springer.com/article/10.1007/s11042-023-16553-w

6. Robert Sewell and Śankara Bālkrishna Dīkshit, *The Indian Calendar* (1896), especially Part I, Articles 4–13, printed pages 2–4: Panchanga, sunrise-starting Vara, Nakshatra, Yoga, Karana, Paksha and Amanta/Purnimanta. Historical reference; its historical astronomical parameters should not be treated as current ephemeris standards.  
   https://ignca.gov.in/Asi_data/34958.pdf

## 12. Open questions for project review

- Which reference edition/year and reference city will be the team's baseline test fixture?
- Will the MVP show the Panchang limb present at sunrise, the current live limb, or both?
- Will the MVP support one declared sidereal convention or multiple selectable regional profiles?
- Is the first release limited to the five daily limbs, or does it also promise festival dates? If festivals are included, which observances and regional rules are in scope?
- Which exact printed IMD pages/daily entries will the team record as validation evidence?

## 13. Handoff status

This is a research draft intended for project-lead and lead-developer review. It supplies domain definitions, mathematical divisions, name lists, known calendar conventions and a checklist of unresolved calculation decisions. It does not approve a technical architecture or claim that the current backend is validated against real Panchang data.

**Next gate:** project lead and lead developer review the research and agree the reference conventions and validation cases before implementation proceeds.
