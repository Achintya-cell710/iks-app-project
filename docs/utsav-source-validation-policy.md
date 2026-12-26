# Utsav Darshan — Source Registry and Validation Policy

Last reviewed: 2026-12-26

## Why this registry exists
This is a research and provenance register, not a claim that every listed source has been licensed or integrated. A source's inclusion does not grant permission to copy its content.

## Source hierarchy
1. Official astronomical baseline: IMD Positional Astronomy Centre's Rashtriya Panchang.
2. Regional publisher or temple/community authority: use the edition and method appropriate to the selected calendar tradition.
3. Independent comparison: Drik Panchang or another independently computed reference.
4. Human review: regional scholar/temple/community review for unresolved differences.

## Required checks before production
- Confirm current edition/year and exact regional coverage.
- Record location, timezone, sunrise convention and calculation method.
- Record whether the source uses Drik, Vakya, Amanta, Purnimanta or another convention where relevant.
- Compare a representative sample of Tithi boundaries and festival observance dates against at least two independent references.
- Have disagreements reviewed by a knowledgeable regional reviewer; document the decision and its rationale.
- Check publisher terms, copyright, API terms and written reuse permission before importing any data.
- Keep source attribution with every event occurrence.
- Never use a generic holiday list as a replacement for a regional Panchang.
- Never fill an unsupported region with another region's dates.

## Known candidates
See `data/utsav-source-registry.json` for machine-readable publisher, profile, URL, intended role, limitations and status.

Important validated leads:
- IMD says Rashtriya Panchang is published by the Positional Astronomy Centre in Hindi, English and 12 other Indian languages, with Panchang and astronomical data. It is a standardised national reference, not a replacement for all local customs. https://mausam.imd.gov.in/responsive/rashtriyPanchang.php
- Kalnirnay identifies seven language editions and Marathi regional variants including Mumbai, Kolhapur/Konkan, Upper Maharashtra and Middle Maharashtra/Pune. https://www.kalnirnay.com/products/calmanac-editions
- SGPC publishes Nanakshahi Calendar and Jantri. https://sgpc.net/nanakshahi-calendar/
- TTD announced 2027 calendar publications through its official channels. https://news.tirumala.org/ttd-2027-calendars-and-diaries-available-for-online-booking-_-%E0%B0%AD%E0%B0%95%E0%B1%8D%E0%B0%A4%E0%B1%81%E0%B0%B2%E0%B0%95%E0%B1%81-%E0%B0%86%E0%B0%A8%E0%B1%8D%E0%B0%B2%E0%B1%88%E0%B0%A8/
- For Odisha, the reported SJTA 2026–27 approval lists Kohinoor, Radharaman, Bhagyadeep, Arunodaya and G.N. Tripathi. Obtain direct SJTA confirmation and the approved editions before production. https://ommcomnews.com/odisha-news/sjta-approves-five-panjikas-for-2026-27-warns-of-strict-action-against-errors/
- Mathrubhumi Panchangam 2026–27 is listed as a Malayalam publication. https://www.mbibooks.com/product/mathrubhumi-panchangam-2026-2027/

## Additional regional source leads
- Gupta Press Panjika describes itself as a Bengali almanac publisher with tithi, nakshatra and yoga data: https://guptapresspanjika.org/about-us/
- Kannan Panchangam states that it provides both Vakya and Thirukanitha methods and distinguishes Tamil Nadu calculations using Thanjavur sunrise: https://kannanpanchangam.com/
- Bisuddha Purnanga Panjika advertises Assamese Panjika editions prepared in Guwahati: https://bisuddhapurnangapanjika.com/
- The Jain Digambar Panchang page documents its source as a printed Digambar Panchang and explicitly notes local sangh variation: https://thejainreligion.in/panchang/digambar/

These are candidates for review, not blanket endorsements. Jain Digambara and Shvetambara calendars must be handled separately; Buddhist calendars also require tradition-specific sources and must not be represented by one pan-Indian date set.

## Current product status
The webpage preview has a regional profile selector. Only a curated Maharashtra 2027 Pune-reference dataset is connected. The other profiles are resolver placeholders and must remain visibly marked as not yet connected until their dates and rules pass review.
