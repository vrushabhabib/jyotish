# System design - how a reading is made so that nothing present is missed (13 Nov 2026)

## The pipeline
1. **Intake** - birth data, the real doubt in the birth time, and 10-15 dated life events collected BEFORE any chart statement (kb/readings/kundli-intake.md).
2. **Compute** - `python3 -m engine.report ... --out DIR`. One command; no position, date or strength is ever worked out by hand. Two independent ephemeris engines must agree.
3. **Register** - the worksheet ends with section 15, the FINDINGS REGISTER (`engine/findings.py`). Every feature the sources treat as meaningful is a numbered line with its source verse and an evidence word. The same list is in `*.computed.json`.
4. **Verify** - questions about the past, one at a time; control test on the dated events; results into the ledger.
5. **Draft** - each statement in the draft cites the finding it rests on: `[F:H07.judgement]`. A finding that does not matter for this reading is set aside in the open: `[F:Y.Anapha waived: present in a third of all charts]`.
6. **Check** - `python3 -m engine.findings check DIR/name.computed.json DRAFT.md`. It exits with an error while any MUST finding is neither cited nor waived, or a tag matches nothing. A reading is not sent until this passes.
7. **Send** - `python3 -m engine.findings strip DRAFT.md` removes the tags. Forward statements go to the ledger first.

## Why this cannot silently drop information
- A feature that is computed but not in the register: caught by tests (every house and planet must appear; every registered rule must be used, pending or excluded).
- A feature in the register but not in the reading: caught by `check`.
- A method that exists in the texts but not in the engine: listed in the register's "NOT computed" block on every worksheet, and repeated in Part 13 of the reading.
- A statement in the reading with no finding behind it: it has no tag; the reviewer looks for untagged claims.
- A rule pushed further than the evidence: every line carries text / hint / frozen / chance.

## What the register holds today
| Group | ID pattern | Source |
|---|---|---|
| State and dignity of each planet, share of result | `P.<planet>.state` | BPHS; JP 7.58, 8.115-116 |
| Navamsa reversal | `NR.<planet>` | JP 6.36 |
| Who looks at each planet | `ASP.<planet>` | VYJ ch. 9-15 (frozen) |
| Strength by part | `SB.<planet>` | VYJ ch. 17-23 |
| What builds and harms each of the 12 houses | `H01..H12.judgement`, `.degree` | JP 11.1-12 |
| Kind of result of a planet in its house, with verse number | `Q.<planet>` | VYJ ch. 24a-35 |
| What weakens the chart's promise | `BRK.*` | JP ch. 6 |
| Placements where the texts disagree | `DIS.<planet>.<house>` | VYJ 16, 30 v. JP 8 |
| Cautions on a planet's periods | `C.<planet>` | JP 18.27-28 |
| Named combinations, with when they pay | `Y.*` | catalogue; JP 7.66 |
| Method notes that must be quoted | `T.birth-time`, `M.direction` | our tests |

## Build list (status)
| Item | Status |
|---|---|
| Findings register, check, strip, tests | DONE 13 Nov 2026 |
| Navamsa reversal, dignity scale, house judgement with sign-lord step and degree distance, promise-breakers, strength by part, quality grid pointers, source disagreements | DONE (in the register) |
| Kalachakra dasha (`engine/dashas_classical.py`; worksheet section 16) | DONE 13 Nov 2026 - all 16 sequences checked against the totals the text states; periods after the first cycle rest on a rule not in the verses |
| Life-span dasha, periods only | DONE - experimental; several conventions ours; not cross-checked |
| Question-chart module (`python3 -m engine.prashna`) with clock time stamp, fixed verdict rule and ledger logging | DONE - no question scored yet |
| Grid verses stored (`data/vyj_grid.json`, Sanskrit, 10 chapters; children and death chapters deliberately not stored) and printed in the register | DONE - a fixed English wording per verse is NOT stored |
| Candidate timing rules (Rule 19: five rules) | DONE - pre-stated, pushed, then tested: all at chance |
| Intake of new people (`data/intake/EVENTS_FORM.md`, `python3 -m engine.intake check/run/status`) | TOOL DONE - the people are still needed: 0 of 25 good/bad events |
| Strength-part count and eighth-part rule | pending - not tested |
| Vriddha Yavana Jataka part two; Jaimini; Saravali | not read |

## What this does not do
It makes the reading complete and traceable. It does not make it more accurate: accuracy is measured only by the ledger and the control tests, and those still say that the subject of a period has a faint edge and the direction has none.

## The gated road (added 13 Nov 2026, evening) - `python3 -m engine.pipeline`
| Step | Command | It refuses to pass when |
|---|---|---|
| 0 | `preflight` | a test fails on either engine, or the repo is out of step with GitHub |
| 1 | `start SLUG ... --window MIN --events-before-chart yes/no --out DIR` | birth-time doubt or the events question is not answered |
| 2 | `verify SLUG` | fewer than 8 checking questions are scored in the ledger |
| 3 | `gate SLUG DRAFT.md --verdicts V.json` | a MUST finding is untouched; a tag matches nothing; the linter finds forbidden wording, the requester's name, an untagged chart claim or a prediction resting on frozen/chance evidence; the independent review has not marked every paragraph "supported" |
| 4 | `send SLUG DRAFT.md --out FINAL.md` | the draft changed after the gate |
Re-running a step wipes the steps after it. `status` shows where every case stands. Case files hold step states only.

## Guard for each mistake we have made
| Mistake | Guard | Where |
|---|---|---|
| A caution in the text skipped | findings register + check | engine/findings.py |
| Anchored questions | events before chart; intake refuses otherwise | engine/intake.py, pipeline start |
| Many rules on the same events | pre-registration; confirmation set | antar-event-rules Rules 18-20; engine/intake.py |
| Our thresholds mixed with the texts' | source + evidence word + text-quality grade on every rule | RULES in engine/findings.py |
| Calculation slips | two engines; PDF cross-check; frozen reference charts | tests/, tests/golden/reference.json (regenerate only on purpose with tools/make_golden.py) |
| Duplicate ledger rows | duplicate guard | engine/ledger.py |
| Claim with nothing behind it; forbidden content; requester named; overclaim | draft linter | engine/lint.py |
| Writer checking his own work | review packet for a separate reviewer; record tied to the draft's hash | engine/review.py |
| Private events lost on reset | private store outside this repo | engine/private_store.py - durable only once the separate private repository exists |
| Wrong statements in my own source notes; unreviewed Sanskrit | NOT automated: text-quality grades flag damaged or convention-based rules; a second reader and scanned print editions are still needed | open |

## Build of 7 Dec 2026 - everything missing from the scope review
Map of every tool and its place on the road: `python3 -m engine.pipeline tools`.
| Item | Module | Status |
|---|---|---|
| Eight conditional star dashas, Chakra, Sthira, Trikona, Drig (BPHS 46); Narayana, Lagna Kendradi, Sudasa, Sree lagna (PVR) | `engine/dashas_bphs.py`; worksheet section 17; register `X.*` | DONE - Narayana order checked against all 36 cells of PVR Table 40; Drig, Kendradi, Sudasa against PVR's examples; star-dasha totals against BPHS. Untested as predictors |
| Annual chart (Tajika): year lord, Muntha, aspects, yogas, Harsha and Panchavargeeya bala, 36 sahams, Mudda and Patyayini | `engine/tajika.py`; section 18; `X.tajika_year` | DONE from PVR ch. 27-30 - Hadda part missing (flagged); Tajika Neelakanthi not available |
| Choosing a time (muhurta): panchanga, Rahu kalam, tara, Moon strength, ten activity rule-sets, ranked windows with reasons | `engine/muhurta.py` | DONE - Varahamihira (VP, BY, BS) via agent reading + PVR Table 79; log chosen times in the ledger (kind muhurta) |
| South Indian ten-point match + Vivahapatala 25-26 | `engine.matching.porutham` | DONE - modern web source; almanacs differ |
| Transit blocking points (vedha) | `engine.transits.gochara`; section 20 | DONE - Phaladeepika 26 via English summary; Sun and Mercury pairs [?] |
| World and trade view (Brihat Samhita 19, 41; mundane new-year charts) | `engine/samhita.py` | DONE - year lord is our convention |
| Remedies tied to the chart, Ishta devata, Pushkara degrees | `engine/remedies.py`; section 19; `X.ishta`, `X.remedies` | DONE - BPHS 84 + PVR ch. 34; animal gifts not relayed |
| Reading checklist: 12 more life headings incl. intimacy | `engine/complete.py` (39 headings); `kb/life-areas/added-subjects.md` | DONE |
| Sarvatobhadra chakra, Kala dasha, Pushkara navamsa, Dagdha signs, Avayogi, Lajjitadi states | - | NOT BUILT - no reliable free source (listed in the register's NOT-computed block) |
| Re-reading of the 7 Dec sources verse by verse | - | PENDING - needs the built-in browser |

### Round 2 of 7 Dec 2026 - from an independent coverage audit (52 gaps found, 35 buildable from our notes)
| Item | Module | Worksheet |
|---|---|---|
| House chapters BPHS 12-23 (114 combinations), houses from their significator, fixed significators, source of income (BJ 10, JP 15), appearance pointers, women's-chart verses (non-moral, non-health), Moon on a JP 1.57 degree (internal) | `engine/bphs_houses.py` | 21, `BH.*` |
| Karakamsa results (BPHS 33), arudha (29) and upapada (30) results, graha arudha, ruler connections (40), remaining raja yogas (39), Moon yoga (37.2-4), renunciation details (79.9-13, BJ 15) | `engine/jaimini_results.py` | 22, `JR.*` |
| Reading the periods: BPHS 50 sign-dasha rules, grades (complete ... empty), chart at the start of a period, star-count rules, JP ten states, thirds of a period | `engine/dasha_reading.py` | 23, `DR.*` |
| Karaka, Yogardha, Parashara's Kendradi (lagna and AK), Rashi-in-star, Tara, Ashtakavarga, Naisargika, Varnada dashas; five Vimshottari levels; Parashara's Chara sub-order with paka/bhoga; Sudarshana months and steps | `engine/dashas_bphs.py` | 17 |
| Graded divisional dignities, Vimshopaka second measure, temperament (BPHS 76), qualities (77) + matching rule, transit refinements (PD 26), Ashtakavarga avoid-days and karaka houses (BPHS 70), father's chart, lookups, argala refinements, bhava bala / houses from Sun / D40-D45 printed | `engine/chart_extras.py` | 24, `CE.*` |
Not built and why: Manduka and Panchasvara (step pattern / vowel table not in our notes); D60 named parts (names not in notes); PVR's extra divisions D5-D150 and drekkana variants (no rules in notes); Tajika Hadda table and remaining Tajika yogas (tables not extracted). Excluded on purpose: every length-of-life, death, illness, children-count and moral-label method (listed inside each module's EXCLUDED).

### Round 3 of 7 Dec 2026 - second search for what was still missing
Found and built: Tajika Hadda table (PVR Table 72) now in Panchavargeeya; retrograde rules for ithasala; eight more Tajika yogas (Manahoo, Gairi-kamboola, Khallasara, Duhphali-kutta, Duttota, Thambira, Kutta, Durupha); Yogi, Avayogi and Duplicate Yogi; Pushkara navamsa; D5, D6, D8, D11; the sixty D60 part names (`engine/sphutas.py`, worksheet section 25, `SP.*`).
Still not built after three searches, each with its reason in the register's pending list: Sarvatobhadra chakra (no free page gives the grid cell by cell); Dagdha signs (roster only in an image); Manduka, Panchasvara, Kala dashas (BPHS 46 page blocked by an unanswered approval pop-up; can be retried); PVR's D81-D150 and drekkana variants (not in the book); Jaimini sutras, Tajika Neelakanthi, Muhurta Chintamani, Saravali (no free text or needs the browser). Source-terms warning for sanskritdocuments.org recorded in kb/SOURCES.md.
