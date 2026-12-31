# Daily Kala Framework — Research Specification (Draft)

> **Status:** Research draft; not an implementation or approved regional convention.
> **Scope:** Daily time windows derived from local sunrise/sunset and weekday for the first comprehensive KalaDrushti Panchang breadth milestone.
> **Validation pilot:** Pune, Maharashtra, India.
> **Last researched:** 2026-12-31.

## 1. Purpose and safety of interpretation

This document establishes the research and calculation boundaries for:
- Rahu Kaal
- Yamaganda Kaal
- Gulika Kaal (also encountered as Gulika Kalam / Kulika / Mandi in different sources)
- Abhijit Muhurta
- Brahma Muhurta
- Dur Muhurta

These names do not all describe the same kind of interval. Some are weekday-assigned daylight divisions; others are Muhurta divisions of day or night. They must not be forced into one generic algorithm.

A displayed interval is a traditional calendrical indication, not a guarantee of an outcome. Avoid presenting all six as universally inauspicious or auspicious. In particular, the consulted *Kalaprakasika* translation explicitly says Gulika is not considered inauspicious in its discussion, even though many modern almanacs label Gulika Kalam as a period to avoid. This interpretative difference must remain visible in research and must not be silently flattened.

## 2. Common time and calculation contract

Every interval calculation must receive:
- A civil date in the selected location's IANA time zone.
- A location with validated latitude and longitude.
- A sunrise and sunset instant for that local date, with provider, convention and provenance.
- The local weekday associated with the calendrical day definition.
- An explicit tradition/profile identifier once regional conventions are approved.

Rules:
1. Store and compare instants in UTC; format only at the presentation boundary in the selected IANA time zone.
2. Never use fixed clock-time tables (for example, 06:00–18:00) as production outputs.
3. Do not silently substitute device timezone for a missing location timezone.
4. Do not calculate when sunrise/sunset is missing, invalid, or inconsistent with the selected local date. Return unavailable with a reason.
5. Document whether a period is half-open [start, end), and test exact start/end boundaries.
6. Do not activate these calculations in the production Panchang endpoint or UI until the astronomy/sunrise convention gate and regional review are accepted.

The existing frontend solar-time approximation is not an approved source for authoritative Panchang windows. The current Pune Rahu Kaal pilot remains an estimate pending validation.

## 3. Weekday-assigned daylight eighths

### 3.1 Shared arithmetic

For a profile that adopts the common sunrise-to-sunset eighth-part method:

- Let S be local sunrise and E be local sunset as instants.
- Daylight duration D = E - S.
- Eighth length L = D / 8.
- Segment n (1-based) is [S + (n-1)L, S + nL).

The weekday selects the segment. This makes the clock times location- and date-dependent. The formula must retain sub-minute precision internally; display rounding is a separate policy.

### 3.2 Weekday segment table (candidate common convention)

Segment numbers count forward from sunrise.

| Weekday | Rahu Kaal | Yamaganda | Gulika Kaal |
|---|---:|---:|---:|
| Sunday | 8 | 5 | 7 |
| Monday | 2 | 4 | 6 |
| Tuesday | 7 | 3 | 5 |
| Wednesday | 5 | 2 | 4 |
| Thursday | 6 | 1 | 3 |
| Friday | 4 | 7 | 2 |
| Saturday | 3 | 6 | 1 |

The table is corroborated by the consulted translation of *Kalaprakasika* and modern methodology pages. It is a candidate shared convention, not yet an approved Maharashtra-specific profile.

### 3.3 Interpretation notes

- Rahu Kaal is commonly treated as a period avoided for initiating auspicious work.
- Yamaganda is commonly treated as a period to avoid, with some sources especially associating it with journeys.
- Gulika has a significant interpretation difference: common contemporary Panchang displays may mark it as avoidable, while the consulted *Kalaprakasika* translation says Gulika is not considered inauspicious. UI wording must not declare a universal rule until Acharya/regional review settles the product's interpretation.
- Preserve alternate labels (Gulika Kalam, Kulika, Mandi) as aliases, not as proof that all regional systems calculate or interpret them identically.

## 4. Abhijit Muhurta

### 4.1 Candidate calculation

One documented contemporary convention divides local daylight into 15 equal Muhurta portions and identifies the 8th portion as Abhijit. With daylight duration D = E - S:

- Muhurta length = D / 15.
- Abhijit candidate interval = [S + 7D/15, S + 8D/15).

This is centred around the midpoint of daylight, but is not necessarily 12:00 civil clock time and is not a fixed 48-minute interval when daylight is not 12 hours.

### 4.2 Unresolved rules

- Several methodology sources state Abhijit is not used on Wednesday; this exclusion requires primary textual and Maharashtra almanac confirmation before adoption.
- Muhurta suitability can depend on activity-specific rules and other Panchang factors. Do not label the interval as universally auspicious or a substitute for a complete Muhurta analysis.
- Confirm whether the selected Maharashtra profile uses this equal-daylight 15-part convention and how it handles high-latitude edge cases.

## 5. Brahma Muhurta

### 5.1 Important source disagreement

The consulted sources do not support one silently assumed universal boundary:

- One interpretation identifies Brahma Muhurta as the 14th of 15 Muhurtas in the night, i.e. the interval beginning 96 minutes before sunrise and ending 48 minutes before sunrise when Muhurta is fixed at 48 minutes (or a proportional night-Muhurta if night is divided into 15 equal parts).
- An *Ashtanga Hridayam* teaching/commentary source describes the 14th night Muhurta and explains the 48-minute unit; an Ayurvedic explanatory text associates it with the second half of the final three-hour Yama.
- Another traditional practice source describes Brahma Muhurta as the last 48 minutes before sunrise.

These are materially different intervals. The app must not pick one based on popularity or convenience.

### 5.2 Required decision

Research and Acharya review must select and name the adopted convention, including:
- Whether night is divided into 15 equal temporal Muhurtas or uses fixed 48-minute units.
- Which numbered night Muhurta is called Brahma Muhurta in the selected tradition.
- Whether its end is 48 minutes before sunrise or at sunrise in a given lineage.
- Whether local almanacs provide a distinct regional rule.

Until resolved, Brahma Muhurta calculation is **blocked**. Do not display a guessed interval.

## 6. Dur Muhurta

Dur Muhurta is not another daylight eighth. Sources commonly express it as weekday-dependent numbered Muhurtas within the daytime, and some weekday rules also include a night Muhurta.

One contemporary methodology page attributes the following daytime positions to *Muhurta-cintamani* 6.50 and 6.52:

| Weekday | Candidate daytime Muhurta positions |
|---|---|
| Sunday | 14 |
| Monday | 9 and 12 |
| Tuesday | 4 (and a separate 7th night Muhurta is also mentioned) |
| Wednesday | 8 |
| Thursday | 6 and 12 |
| Friday | 4 and 9 |
| Saturday | 1 and 2 |

If the selected profile divides daylight into 15 equal Muhurtas, position k is [S + (k-1)D/15, S + kD/15). This table and the treatment of Tuesday's night period require primary-source verification and regional review. The Tuesday night interval must not be omitted from a complete implementation, nor guessed from the daytime table.

## 7. Required tests before implementation

### Shared interval arithmetic
- Segment 1 starts exactly at sunrise.
- Segment 8 ends exactly at sunset.
- Adjacent segments meet without gaps or overlap.
- Sum of eight segment durations equals daylight duration within numeric tolerance.
- Sum of 15 Muhurta durations equals daylight duration.
- Non-12-hour daylight produces non-fixed segment durations.
- Leap day, month/year boundary and weekday mapping cases.
- Timezone conversion across UTC date boundaries; no dependence on host machine timezone.
- Invalid coordinates, missing timezone, polar/no-sunrise and sunrise-after-sunset conditions fail closed.
- Exact interval start is active; exact interval end is not active under [start, end).

### Tradition/profile tests
- Golden fixtures for all seven weekdays and all three daylight-eighth periods.
- Wednesday Abhijit exclusion only after approval.
- Brahma Muhurta tests only after a convention is selected.
- Dur Muhurta daytime and Tuesday-night tests only after source/profile approval.
- Separate interpretation metadata from interval arithmetic (especially Gulika).

## 8. Pune validation plan

1. Select a documented Pune sunrise/sunset convention and an independently sourced Pune reference set.
2. Collect at least 14 consecutive dates, covering each weekday twice, with source edition/date/page or URL recorded.
3. Independently transcribe reference intervals; a second reviewer must verify each row.
4. Compare computed and reference start/end instants, preserving source rounding rules.
5. Investigate differences rather than widening tolerances to force a pass.
6. Include dates near daylight-saving/timezone edge cases in general tests even though Pune uses IST.
7. Only after Pune passes should the same approved profile be tested in other cities.

## 9. Open decisions / blockers

| Decision | Status |
|---|---|
| Sunrise/sunset astronomical convention and provider | Open; global project gate |
| Maharashtra weekday/day-boundary profile | Open |
| Adopted interpretation of Gulika | Open; source disagreement |
| Abhijit Wednesday exclusion | Open; primary-source and regional review |
| Brahma Muhurta boundary model | Blocked; material source disagreement |
| Dur Muhurta Tuesday night rule and complete table | Open; primary-source verification |
| Display wording (auspicious/avoidance guidance) | Open; Acharya review |

## 10. Research sources consulted

These sources are research leads, not a substitute for a signed-off Maharashtra tradition profile. Source quality and textual authority must be assessed before final adoption.

1. N. P. Subramania Iyer (translator), *Kalaprakasika*, section on Gulika, Ardhapraharam and Yamaganda, pp. 175–176 (scan/transcription): https://www.astrojyoti.com/wp-content/uploads/2019/09/Kalaprakasika_text.pdf
2. *The Great South Indian Panchangam* by Sree Chilakamarthi Prabhakar Chakravarthy Sharma, discussion and Gulika table: https://chilakamarthi.com/files/documents/CHILAKAMARTHI-PRABHAKAR-CHAKRAVARTHY-SHARMA-PANCHANGAM.pdf
3. Indian Journal of History of Science / INSA, “Standardization of Time-Unit Muhurta through the Science of Sciatherics in Atharva Vedanga Jyotisa”: https://insa.nic.in/writereaddata/UpLoadedFiles/IJHS/Vol15_2_3_SSLishk.pdf
4. *Ashtanga Hridayam*, Dinacaryā Adhyāya explanatory text hosted by Karnataka Sanskrit University: https://sambhasha.ksu.ac.in/CompLing/aayussamskritam/Texts/Illustrated_AH_Sutra_Sthna_Vidyanath_R.pdf
5. Vedangam, “Muhurta — 30 Muhurtas, Brahma & Abhijit, Rahu Kalam” (modern explanatory synthesis): https://vedangam.org/jyotisha/panchanga/muhurta
6. VedicDrishti, “How the VedicDrishti Panchang Is Calculated” (modern methodology; includes Abhijit, Brahma and Dur Muhurta tables): https://vedicdrishti.in/panchang/methodology
7. Panchang Darshan, methodology page (modern methodology cross-check): https://panchangdarshan.com/methodology

## 11. Implementation boundary

This document authorizes research, source collection, profile comparison and test design only. It does **not** authorize:
- Changing the current Rahu Kaal calculation.
- Enabling new periods in the production UI or API.
- Declaring any one regional rule authoritative.
- Bypassing the project's astronomy, sunrise or independent-reference validation gates.

Implementation should begin in a separate reviewed change after the open decisions are resolved.
