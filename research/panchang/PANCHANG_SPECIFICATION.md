# Panchang Specification — IKS Research Handoff

**Project:** KalaDrishti IKS App  
**Workstream:** Member 4 — IKS Research  
**Status:** Revised research draft for project-lead and lead-developer review; baseline conventions and product scope remain pending project decisions  
**Branch:** `research/iks-gate1-revision`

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

The IMD Rashtriya Panchang is a useful national reference, but its stated aim of harmonising regional calendar practices does not imply that every regional Panchang or observance tradition is identical. The Amanta and Purnimanta systems are two ways of naming/reckoning lunar months; they do not change the underlying astronomical Tithi sequence. Under Amanta, a lunar month runs from one new moon to the next. Under Purnimanta, it runs from one full moon to the next; the Purnimanta month begins about a fortnight before the Amanta month of the same name, so the Krishna Paksha month label can differ.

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
- **Current Tithi versus Udaya Tithi regression — 13 December 2026:** the IMD 2026–27 daily entry reports Chaturthi ending at approximately 16:48 IST. At 17:21 IST, expected Current Tithi = Panchami, while the Udaya Tithi for the 13 December sunrise-based day remains Chaturthi. The boundary is expected at approximately 16:48 IST; a current-state display still showing Chaturthi (for example, with around nine hours remaining) fails. See the dated fixture and detailed Tithi note. This case distinguishes two labels; it does not approve an ephemeris, rounding policy, or implementation algorithm.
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

6. Robert Sewell and Śankara Bālkrishna Dīkshit, *The Indian Calendar* (1896), Part I, Article 13, printed pp. 4–5: Amanta and Purnimanta month endings; Article 51, printed p. 31: Purnimanta naming of the waning fortnight; Table II, Part I, printed p. ciii: month/fortnight correspondence. Historical reference; its historical astronomical parameters should not be treated as current ephemeris standards.  
   https://ignca.gov.in/Asi_data/34958.pdf

7. S. K. Chatterjee, “Indian Calendars,” *Indian Astronomy: A Source-Book*, printed pp. 92–95, especially pp. 93–95: Amanta month reckoning, sunrise-based Tithi day number, Maharashtra among the Amanta states, Purnimanta month reckoning, and Shalivahana Saka use in Amanta states other than Gujarat.  
   https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0661941482297D73847158FD39140765/S0252921100105901a.pdf

## 12. Open questions for project review — all pending

No decision has yet been approved by the project lead for the following items. They remain blockers to finalizing a development contract; this research document does not choose defaults.

- **Reference edition/year:** Which exact printed IMD Rashtriya Panchang edition (including language/volume where relevant) will be the baseline? The 1948 Saka Era (2026–27) online daily page is currently a dated research example, not yet an approved permanent baseline.
- **Reference station/city:** Will baseline tests use the IMD adopted Central Station (82°30′ E, 23°11′ N), a Maharashtra city such as Pune or Mumbai, or a pair of national + regional fixtures? Do not mix station-specific sunrise/sunset values across fixtures.
- **Display basis:** Will the app show the Panchang limbs present at local sunrise, the live/current limb at the current instant, or both? If both, what labels and date basis distinguish them?
- **Sidereal convention:** Which sidereal reference/ayanamsha and ephemeris convention will be adopted for Nakshatra and Yoga? IMD values are a validation source, not proof that every regional profile uses an identical ayanamsha.
- **Regional profile:** Will MVP provide one declared convention or selectable regional calendar profiles, including Maharashtra's Amanta Marathi calendar?
- **Festival scope:** Is the first release limited to the five daily limbs, or does it include festival dates? If festivals are included, list each observance and its regional/ritual rules for separate research.
- **Validation archive:** Which exact printed pages/daily entries will be archived, and what comparison tolerances will the team accept? The online IMD daily page is dynamic and should be saved with dated provenance.
- **Hora duration:** The 12+12 variable-day/night model versus the one-twenty-fourth Ahoratra description remains an explicit project decision in `HORA_SPECIFICATION.md`.

## 13. Handoff status

This is a research draft intended for project-lead and lead-developer review. It supplies domain definitions, mathematical divisions, name lists, known calendar conventions and a checklist of unresolved calculation decisions. It does not approve a technical architecture or claim that the current backend is validated against real Panchang data.

**Next gate:** project lead and lead developer review the research and agree the reference conventions and validation cases before implementation proceeds.


## 14. Regional calendar clarification and reference-based validation examples

### Amanta and Purnimanta

- **Amanta (new-moon ending):** a lunar month is reckoned from one new moon to the next. Maharashtra follows the Amanta luni-solar calendar, as do Gujarat, Andhra Pradesh and Karnataka, according to S. K. Chatterjee (printed pp. 93–95).
- **Purnimanta (full-moon ending):** a lunar month is reckoned from one full moon to the next. It begins about a fortnight earlier than the Amanta month bearing the same name; the Krishna Paksha month label is therefore commonly one month ahead of the Amanta label.
- The bright fortnight month name generally matches between the two systems; the principal naming difference is in the waning fortnight.
- **Marathi calendar context:** the traditional Marathi calendar in Maharashtra is Amanta and commonly uses the Shalivahana/Shaka era. Chaitra is the first lunar month; Gudi Padwa is observed on Chaitra Shukla Pratipada as Marathi New Year. The exact civil date changes each year because it follows the lunar calendar. The Government of India's Calendar Reform Committee survey also records Marathi Panchang examples using a luni-solar Amanta calendar and the Shaka era.
- The app should expose the selected month-reckoning profile in its labels/metadata. It must not imply that Purnimanta and Amanta produce different astronomical Tithi instants.

### Recognised-source validation examples

The following are reference snapshots, not claims that every regional almanac must display identical labels:

1. **IMD Rashtriya Panchang, Saka Era 1948 / Kali Era 5126–27 (2026–27 A.D.), daily entry for Sunday 13 December 2026; accessed 13 December 2026.** Published values: Sunday; (Margasirsa Sukla) Chaturthi ending 16:48 IST; Sravana ahoratra; Dhruva ending 12:15 IST; Vishti ending 16:48, then Bava ending 30:05; sunrise 06:33 IST; sunset 17:16 IST. The entry uses the IMD adopted Central Station at 82°30′ E, 23°11′ N (same latitude as Ujjain), not Pune or Mumbai. Preserve the edition, date, station and time basis with any archived validation fixture. The current online daily page is dynamic, so save a dated PDF/screenshot or transcribe it into a repository fixture with provenance for reproducibility.
   https://packolkata.imd.gov.in/panchang/en

2. **IMD Rashtriya Panchang, “Details of the Panchang” (2026–27 online edition):** identifies the adopted Central Station (82°30′ E, 23°11′ N), states that the Panchang day begins at its sunrise, explains that times beyond 24h (25h, 26h … up to around 30h) refer to the following Gregorian date, and specifies that sunrise/sunset use the Sun's upper limb with atmospheric refraction. It also states that Tithi/Nakshatra/Yoga/Karana ending moments are geocentric and apply nationally in IST without local-place correction.
   https://packolkata.imd.gov.in/panchang/en/explanation

3. **Marathi calendar cross-check:** Drik Panchang's 2026 Marathi calendar for Mumbai labels Gudi Padwa on 19 March 2026 as Chaitra Shukla Pratipada and identifies the year as Shaka Samvata 1947–1948. This is a regional calendar example, not a replacement for the IMD astronomical reference.
   https://www.drikpanchang.com/marathi/calendar/marathi-calendar.html?geoname-id=1275339

For final Gate 1 acceptance, the lead developer should archive the exact edition/year and selected reference location (preferably an agreed Maharashtra location for Marathi-calendar validation), then record exact values and comparison tolerances. Dynamic daily pages should be saved as dated snapshots or replaced with the printed edition/page reference so the validation remains reproducible.

### IMD time notation: times beyond midnight

The IMD Rashtriya Panchang uses a sunrise-to-next-sunrise day for its daily entries. Its explanatory notes say that a phenomenon continuing beyond midnight is shown as 25h, 26h, etc. (up to around 30h), meaning the corresponding hour on the following Gregorian civil date. Therefore:

- `24:00` is midnight (00:00) at the start of the next civil date.
- `25:00` is 01:00 on the next civil date.
- `30:05` is 06:05 on the next civil date.

For the 13 December 2026 IMD entry, Bava ending at `30:05` resolves to **06:05 IST on 14 December 2026**. It remains part of the 13 December sunrise-based Panchang entry because the next sunrise has not yet occurred. Store the source Panchang date separately from the resolved civil timestamp; do not parse `30:05` as an invalid clock time or attach 06:05 to 13 December.

The same IMD notes state that the daily entry's adopted Central Station is 82°30′ E, 23°11′ N; its solar timings are in IST. Phenomenon ending moments (Tithi, Nakshatra, Yoga, Karana) are geocentric and given in IST, so they do not require a location correction. Sunrise/sunset are station-specific and must not be represented as local Pune/Mumbai values.

### Separate Hora research

Hora is supplementary and is not a sixth limb of the canonical Panchang. The separate document `research/panchang/HORA_SPECIFICATION.md` records the planetary sequence, weekday starting lord, sunrise/sunset anchoring, competing duration descriptions, source differences and worked examples. **KalaDrishti has not selected a Hora duration convention.** The ePanchang example reproduces a secondary calculator's 12+12 method; the IMD example is only a conditional derivation from official solar times, not an IMD Hora publication.
