# Antardasha event rules — what a sub-period can and cannot deliver

Added 4 Oct 2026 after a 20-line verified timeline (Hoang Anh, b. 1993) scored 14 hits / 6 misses.
Every miss broke one of the rules below. Every hit obeyed them. These rules are mandatory before any
dated prediction is written.

## Rule 1 — Sambandha test (connection test)
An antar (sub-period) lord delivers an event in a life area ONLY if it has sambandha with that area's
house, house lord or karaka. Sambandha = any of:
- occupies the house
- owns the house
- conjoins the house lord or karaka
- aspects the house, its lord or its karaka (full aspect; Mars 4/7/8, Jupiter 5/7/9, Saturn 3/7/10, others 7th only)
- disposes the house lord or karaka (they sit in its sign)
- is the nakshatra lord of the house lord / karaka (KP-style, secondary)

No sambandha → that antar gives results of the lord's OWN houses and placement, nothing else.
Never borrow an event from the neighbouring antar. A relationship in antar N does not imply one in antar N+1.

Verified on the test chart (Aries lagna, Venus 12th = 7L, Jupiter husband karaka in 6th):
| Antar | Link to Venus / 7th / Jupiter | Predicted | Actual |
|---|---|---|---|
| Rahu–Venus | Venus itself | relationship | yes |
| Rahu–Sun | none (Sun 10th, aspects 4th) | relationship | NO — study/career only |
| Rahu–Moon | Moon 6th aspects 12th (Venus) — weak | heartbreak | partial — friendship quarrel only |
| Rahu–Mars | none (Mars 3rd aspects 6/9/10) | someone returns | NO — independence, effort |
| Jup–Jup | Jupiter = husband karaka, aspects Venus | sincere relationship | yes |
| Jup–Sat | Saturn aspects 7th AND Venus | marriage talk | yes |
| Jup–Mer | none (Mercury 11th aspects 5th) | online relationship | NO — job move to global agency (11th) |
| Jup–Ketu | Ketu in Venus's sign (disposed by 7L) | ending | yes |
| Jup–Venus | Venus itself | foreign partner | yes |

Weight of link: occupancy/ownership/conjunction = strong; aspect from a strong planet = strong; aspect
from the chart's weakest planet (Shadbala rank last) = weak, needs a second link or a transit trigger.

## Rule 2 — Karakas by gender
- Woman's chart: husband karaka = JUPITER. Venus = her own desire/attractiveness, still 7L if it owns the 7th.
- Man's chart: wife karaka = VENUS.
- Mercury is NEVER a spouse karaka. (Error made once; do not repeat.)
- Father = Sun (and 9th), mother = Moon (and 4th), siblings = Mars (and 3rd), children = Jupiter (and 5th).

## Rule 3 — Read the 6th house as contest first
The 6th is illness, debt, enemies — AND competition, service, exams, scholarships, employment, winning
against rivals. A benefic (Jupiter) or a vargottama planet in the 6th tilts it to "defeats enemies" (Viparita
flavour). Health lines held on the test chart; "setback / dropout / obstacle" lines failed while the native
was winning scholarships and topping her class.

## Rule 4 — No invented specifics
Write the house meaning and stop. 12th = foreign/travel/private; do not add "alone". 11th = network/
gains; do not add "visa". 7th by Saturn = older/serious partner; do not add a profession. Specifics the
chart cannot carry are the first things a sceptical native will mark false.

## Rule 5 — Internal consistency
Before sending a timeline, reread it top to bottom. "First employment" cannot appear in two periods.
A pattern stated at the end ("five or six relationships") must equal the count in the lines above.

## Rule 6 — Timing is Moon-based; do not shift birth time to fix interpretation
Dasha boundaries and transits over the Moon do not move with ±10 min of birth time. If dates land and
meanings miss, the fault is interpretation (Rules 1–5), never the clock. Shift the lagna only when
lagna-dependent facts (health from 6th, mother from 4L, secret vs open love from Venus's house) fail.

## Rule 7 — Verification protocol (what worked)
1. Cast both candidate lagnas when birth time is within 15 min of a sign boundary.
2. Ask 3–4 questions where the two lagnas give OPPOSITE answers (never Moon-based facts, which hold in both).
3. Then send dated periods, ages first, and let the native answer cold.
4. Keep misses visible in the native's copy ("chart said / you said"). Honesty is what buys trust for the future sections.
5. Score: ≥70% hits with zero timing misses = chart confirmed; proceed to future. Record misses here.

## Rule 8 — Sambandha cannot rectify a birth DATE (tested 20 Oct 2026)
Test: one native, home birth, no record. 11 dated life events + 4 transit checks + 6 static facts scored with one fixed
rubric on 248 candidate charts (every day ±30 days, four times in the 9–10am window). Median 13.5/18, recorded date 15/18
(top ~7%), best 15.5/18 — half a point, i.e. noise. Almost any date "links" its sub-period lords to the event's house,
because each planet owns/occupies/aspects/disposes several houses. Consequences:
- Do NOT say "the timing works" because the events fell in linked sub-periods after the fact. That passes for most dates.
- The real accuracy measure is forward predictions answered cold (here 5/14 = 36%).
- To rectify a date, use facts that change sharply with the Moon: festival/tithi memory (e.g. "day after Ram Navami"),
  Sade Sati/Ashtama Shani onset months, nakshatra-based dasha START months matched to a sharp life change.

## Rule 9 — Lessons from the same case (misses turned into rules, single case: treat as provisional)
- Ketu in the 3rd + Saturn and Mars aspecting the 3rd = no younger siblings (native was youngest of four), even with an
  own-sign Moon in the 3rd. Do not let one dignified occupant outvote three malefic influences.
- Injury location: read the HOUSE that Mars and Saturn both afflict (3rd = arms/shoulders), not the sign Mars sits in.
- A Ketu mahadasha that follows a loss reads as quiet and withdrawn (living with family, no new relationship). Do not
  assign events to Ketu antardashas from transits alone — two forecast events in that period both failed.
- A sub-lord conjunct the 7th lord can deliver marriage even when it is also the career lord (9L+10L Saturn conjunct
  7L Mars gave marriage, not a first job). List every area the sub-lord links to before choosing one.
- Spouse's age: Saturn with the 7th lord predicted an older husband; the second husband was 4 years younger.
  Second marriage may need the 2nd house (8th from 7th) as well as the 7th. Unresolved.

## Rule 10 — The calculator is checked before the chart is (added 11 Nov 2026)
A reading is only as good as its positions. On 20 Oct 2026 a fallback calculator written in the chat read planets in the wrong reference frame. Every planet was 8 arc-minutes off for a 1990 birth, and every dasha date about two months early. The check made at the time ("within 3 arc-minutes of AstroSage", "ingress dates match") was too loose to catch it.
- Run `python3 -m pytest -q tests` at the start of every session. The tests compare the engine with JPL Horizons and a printed AstroSage chart.
- A cross-check passes at 1 arc-minute for planets, not 3. Above that, find the reason.
- Eight arc-minutes of Moon equals two months of Vimshottari. Any statement dated to the month depends on the Moon to the minute of arc and on the birth time to about four minutes of clock time. Say so.

## Rule 11 — A timing method is trusted only after a back-test (added 12 Nov 2026)
The five-system convergence vote (Vimshottari main and sub lord, Yogini, Chara, Jupiter-Saturn double transit) looked rigorous. Tested on the eight dated past events on file, a 4-of-5 month caught 2 and missed 6 (career 2 of 3, marriage 0 of 3, home/property 0 of 2). One of the two charts is unconfirmed and eight events prove little either way, but the method has NOT earned the right to veto or to date anything alone.
- Every new timing method gets `engine.convergence.backtest` on known events before it is used in a reading; counts are stored in `data/`.
- Agreement between systems that share inputs (Vimshottari and Yogini both start from the Moon's nakshatra) is not independent confirmation.
- Shadbala (12 Nov): settled against two references. Mercury's Saptavargaja, the Hora lord and the dwadasamsa boundaries follow Raman's worked example exactly; AstroSage deviates on all three. The Moon's paksha bala is doubled (Raman, BPHS).


## Rule 12 — A sub-lord joined to Rahu is not read on its strength alone (added 13 Nov 2026, one case: provisional)
First miss of the rebuilt system. A sub-period of the 4th and 11th lord, second in Shadbala, in a friend's sign and well placed from the dasha lord, was read as "earnings improve and the home base changes". The person reported the opposite for earnings; the move came a year later.
What was skipped: the sub-lord sat within about 3 degrees of Rahu, and the texts say a planet joined to Rahu does not give good in its period (Jataka Parijata 18.28 - rule 13 in `dasha-systems.md`); Saturn was also in the 8th from the Moon for most of the period.
- Before reading the good side of a sub-lord's houses, check rule 13 of `dasha-systems.md` (debilitated, joined to a debilitated planet, joined to Rahu). If it applies, state the houses as the subject and do not promise the gain.
- Strength (Shadbala rank) decides how much a planet can do, not whether a planet tied to Rahu does it cleanly.
- One case only. Counts for and against go in the ledger; drop this rule if later cases contradict it.

## Rule 13 — Movable significators are shown in the link test, not yet counted (added 13 Nov 2026, under test)
The link test counts houses, their lords and the fixed significators. A sibling's birth fell in the sub-period of a planet with no such link to the 3rd or 11th; that planet was the native's movable significator of siblings by Parashara's own list (BPHS 32.13-16).
- The worksheet now marks the movable significator of each area with 'm' in the link-test table. It is displayed only.
- Evidence so far, sibling births on file (3 births, 2 charts): the house-and-fixed-significator test covered 2 of 3; the third is the case above. In one of those charts five of nine planets are strongly linked to siblings, so the test barely discriminates for this area anyway.
- Do not state an event on an 'm' alone. Promote it to a counted link only if forward-logged cases support it; drop the mark if they do not. Keep the count here.

## Rule 14 — Fix first (standing instruction of the owner, 13 Nov 2026)
Whenever a mistake, a gap, a limitation that can be reduced or an improvement to the process is found - during verification, a reading or any other work - it is fixed before the next question is asked or the next statement is made: the rule is written here, the check is coded into the engine where it can be coded, a test is added, the worksheet is rebuilt, and the change is pushed. Only then does the work continue. What cannot be fixed is stated plainly as a limit instead.

## Rule 15 — Dates are collected before the chart is shown; every verified chart gets a control-chart test (added 13 Nov 2026)
`python3 -m engine.control EVENTS.json --n 1000 --save` scores each rule on the real chart and on 1,000 charts with a wrong birth moment (events file kept outside the repository; only counts are saved in `data/control_tests.json`).
First run, one chart: with all 11 dated events from the verification answers the sub-period link rule scored 9 of 11 against a control average of 6.2 (11% of wrong charts did as well; link-or-movable 4%; link-and-polarity 7%). But four of those dates had been given in reply to questions that named the chart's own period. On the 7 independently dated events the edge disappears (31%, 16%, 22%). The main-period lord's link did worse than the controls in both runs (80% and 93%).
- A "yes" to "did X happen in period P?" yields a date anchored to the chart. Such dates may be scored as checks but must NOT be used as evidence that the timing works.
- Therefore: at intake, BEFORE any chart statement is shown, ask the person for 10-15 dated events of their life from their own memory or documents (month and year where possible; births, moves, jobs started and lost, marriage, losses, court matters). Store them outside the repository and run the control test on them.
- Report the control-test table in Part 1 of the reading beside the verification score. Near 50% = the rule says nothing about this person.
- No rule is called supported on one chart. Pool the counts across charts in `data/control_tests.json`; a rule that stays near or above 50% across several charts is demoted (the main-period link is the first candidate).

## Rule 16 — Blind checks: seal the windows, then ask for the date (added 13 Nov 2026)
Asking "did X happen in period P?" anchors the answer (Rule 15). The blind form removes that:
1. Choose an event type whose date is not yet known. `engine.control.indicated(birth, sex, area, polarity, start, end)` lists the sub-periods the rules point to and the share of the span they cover - the chance of a hit by luck. Prefer types where the share is under about a third; above half the check cannot discriminate and is not asked.
2. Log the windows in the ledger with `--kind blind` and push BEFORE asking. The commit time is the seal. Do not show the windows.
3. Ask only for the date ("which month and year did ... happen?"), one question at a time.
4. Reveal the sealed windows, score hit or miss (no "partly" for a single dated event; an event with several dates is scored date by date), and compare the hit rate with the average sealed share.
5. The dated answers go into the person's private events file for the control-chart test.
- **Choice form (added the same day, first chart).** Most people do not carry dates in their heads: three open "when did it happen?" questions in a row could not be answered. Offer instead three or four periods that together cover the plausible span, cut at the chart's own sub-period boundaries, WITHOUT saying which the chart points to; the person picks one (or names the month). Recognition is easier than recall and the answer is still blind. Chance of a hit by luck = the share of the offered span inside the sealed windows. Never fall back to "the chart says X - right or wrong?" (Rule 15).
- First blind result: one scorable answer out of four questions, a miss (sealed share 25%).
- Second blind result (same chart): best period for income fell in salaried years, outside the sealed "money, good" windows (share 31%) - a miss. Observation to test on other charts, NOT acted on from one case: the "money" row uses the 2nd and 11th houses and Jupiter only, so pay from employment (a 10th-house matter) is invisible to it; the same years were inside the "career, good" windows. If employed people's best-income years keep falling in career windows, the money row for an employee should read 2nd, 10th and 11th together.
- Running blind tally, first chart: 5 asked, 2 scorable, 0 hits (about 0.6 expected by luck).

## Rule 17 — What the pooled control test says so far (13 Nov 2026; 5 charts, 37 dated events, 10 exact dates)
`engine.control.pool` on every dated event in the stored answers (counts in `data/control_tests.json`):
| Rule | Real charts | Wrong charts (average) | Wrong charts as good | Same on the 28 cleanly dated events |
|---|---|---|---|---|
| Sub-period lord strongly linked to the event's area | 26 of 37 | 20.3 | 7% | 21 of 28, 5% |
| Main-period lord linked to the area | 16 of 37 | 20.4 | 89% | 10 of 28, 94% |
| Good/bad by house from the dasha lord + caution column | 13 of 27 | 13.9 | 74% | 11 of 21, 63% |
| Good/bad by Parashara's full template (house from lagna, dignity, house from dasha lord) | 13 of 24 | 12.5 | 51% | 13 of 19, 18% |
Working conclusions until more data arrives (each to be re-run whenever a chart is added):
1. **What a sub-period is about** (the link test) is the only rule with any edge - a hint, not a finding (7%, and one of the five charts scored far below its controls).
2. **The main-period lord's link carries no information** here and is not used as evidence for an area; it stays only as the frame the sub-periods sit in. The convergence table's main-period vote is to be read with that in mind.
3. **Whether a period goes well or badly is at chance** by both methods. Until that changes, a reading states the SUBJECT of a period and marks any good/bad direction as unsupported by the project's own data. The caution column of Rule 12 stays as a brake on promising gains; it is not evidence that a period will go badly.
4. The gap is therefore specific: judging direction, and timing finer than a sub-period. More people with independently dated events is the only way to close it; more reading of the texts helps only if it yields a different, testable way of judging direction.
- **Added the same day - Parashara's own good/bad measure (ch. 28, ishta and kashta), now coded (`engine.control.ishta_kashta`, worksheet section 9).** Pre-stated rule: a sub-period is good when its lord's ishta exceeds its kashta. Pooled result: 11 of 25, wrong charts average 11.0 (57% as good) - at chance. Three independent ways of judging direction have now been tested and all three sit at chance.
- **Laghu Parashari (all 42 verses, Sanskrit Wikisource) read the same day** and its direction doctrine coded as `polarity_lp` - the rule table was committed (c3a92e2) before the test was run. Pooled result: 7 right of 15 calls, wrong charts average 8.1 (75% as good) - at chance. **Four independent ways of judging good/bad have now been tested - house from the dasha lord with the caution column, Parashara's sub-period template, Parashara's ishta/kashta, and Laghu Parashari's functional natures - and all four sit at chance on 37 events.** The study gap named on the roadmap is closed; the result did not change. What remains is data (more people, exact dates) and the forward ledger.
- Free Sanskrit natal texts found on sanskritdocuments.org and not yet read: Bhrigu Sutram, Chamatkara Chintamani, Laghu Jataka (Varahamihira), Vriddha Yavana Jataka part 1; prashna texts Daivajna Vallabha and Shatpanchashika; plus the unread chapters of Jataka Parijata. They describe planets in houses and signs; none is known to hold a different method for direction or timing, so they are lower priority than data.
- **Three transit rules for good/bad tested the same day** (pre-stated, commit 47e66b4; Parashara 72.30-31 and Laghu Jataka 11.15 put direction in transit through Ashtakavarga): Jupiter and Saturn by house from the Moon 5 of 12 (wrong charts 6.7); by their own Ashtakavarga points 7 of 22 (10.8); by combined points 14 of 25 (12.5). All at chance. Seven direction rules tested in all. Texts read in full the same day: Laghu Jataka, Chamatkara Chintamani, Bhrigu Sutram, Shatpanchashika (`kb/sources/other-texts/README.md`). Gap analysis: `docs/GAP_ANALYSIS.md`.

## Rule 18 — First direction rule above chance, carried by one chart: to be CONFIRMED on new people before any use (13 Nov 2026)
Rule (from the pattern of Vriddha Yavana Jataka ch. 7 and Jataka Parijata 18.60-166; stated before the test): a Vimshottari sub-period is "good" when its lord is Jupiter, Venus, Mercury or the Moon and "bad" when it is the Sun, Mars or Saturn; no call for Rahu and Ketu.
Pooled: 17 right of 25, wrong charts average 11.4, only 1.3% of wrong-chart sets as good. On the 20 cleanly dated events: 13 right, 7%.
Why this is NOT yet a finding:
- By chart: 8 of 8, 6 of 11, 2 of 2, 1 of 2, 0 of 2. One chart carries it; the others sit at chance.
- It is the eighth direction rule tried on the same events; one in eight reaching about 1% by luck has roughly a one-in-ten chance.
- For the chart with an uncertain birth time the count moves from 9 to 5 of 11 across the hour.
- Good/bad for each event was coded by me.
**Pre-registered confirmation:** the rule is frozen as written. It is to be scored on the next 25 or more good/bad events from people who are NOT among the first five, with dates given before any chart is shown. Confirmed only if fewer than 5% of wrong-chart sets do as well on that new set alone. Until then readings do not use it; Rule 17's "state the subject, not the direction" stands.

### Addendum to Rule 18 — the planet's own Ashtakavarga points as a direction rule (13 Nov 2026)
Rule (Jataka Parijata 10.10-11, written and pushed before the test): sub-lord with 5 or more of its own points in its birth sign = good; 3 or fewer = bad; 4 = no call; no call for Rahu and Ketu.
Pooled: 12 right of 19, wrong charts average 8.2, 10% of wrong-chart sets as good. By chart: 4 of 5, 6 of 10, 1 of 1, 1 of 2, 0 of 1.
Verdict: leaning the right way, NOT a finding (needs under 5%, and this is the ninth direction rule on the same events). Not used in readings. It joins the Rule 18 confirmation set: scored, frozen as written, on the same new people.

## Rule 19 — Five rules from the full reading, written down BEFORE testing (13 Nov 2026)
Stated here and in `engine/control.py`, committed and pushed before any of them was run on any event.
| Rule | Source | Statement | Scored on |
|---|---|---|---|
| link_sib4 | Jataka Parijata 12.2-3 | sub-lord linked to house 3, 9, 11 or 7 or the sibling significator | sibling events |
| link_lagna_tie | Jataka Parijata 12.110, 12.130 | sub-lord linked to the area AND to the lagna | career and home events |
| bad_2_7 | Jataka Parijata 5.50 | when the sub-lord is lord of the 2nd or 7th from the area's house, the event is bad | good/bad events where it fires |
| polarity_aspect | Vriddha Yavana Jataka ch. 9-15 | sub-lord joined or seen only by Moon, Mercury, Jupiter, Venus = good; only by Sun, Mars, Saturn = bad | good/bad events where one side only |
| kc_house | BPHS 46.131-154 | running Kalachakra sign in house 6, 8 or 12 from the lagna = bad; else good | good/bad events |
How they will be read: five more rules on the same events makes fourteen direction or link variants in all. A single rule needs fewer than 1% of wrong-chart sets as good to be worth a note, and even then it goes to the confirmation set of Rule 18 - it is not used in a reading on this evidence. Held back, still untested: strength-part count (VYJ ch. 17-23) and the eighth-part rule (VYJ ch. 8).

### Result of the Rule 19 batch (13 Nov 2026, same evening; 5 charts, 37 events, 1,000 wrong-chart sets)
| Rule | Right | Wrong charts average | Wrong-chart sets as good |
|---|---|---|---|
| link_sib4 | 4 of 5 | 3.9 | 69% |
| link_lagna_tie | 4 of 12 | 2.4 | 23% |
| bad_2_7 | 1 of 4 | 2.5 | 94% |
| polarity_aspect | 7 of 15 | 6.2 | 43% |
| kc_house | 14 of 27 | 14.8 | 78% |
None is above chance. The wider sibling net (3, 9, 11, 7) links almost any chart, so it tells nothing. The Kalachakra house rule is at chance; most of the events fall in periods that rest on the unsourced continuation rule, so this is a weak test of Kalachakra itself. No rule here is used in a reading. Direction rules tried so far: twelve; one at 1.3% carried by one chart (Rule 18), one at 10%, ten at chance.

## Rule 20 — The two held-back rules, written down BEFORE testing (13 Nov 2026)
| Rule | Source | Statement | Our additions (not in the text) |
|---|---|---|---|
| polarity_parts | Vriddha Yavana Jataka ch. 17-23 v.41-68 | sub-lord's strength parts present minus lacking: +2 or more = good, -2 or less = bad | the thresholds 40/20 of 60 and the +-2 cut |
| polarity_eighth | Vriddha Yavana Jataka 8.16-129 | sub-lord stands in an eighth-part whose owner gave it a point = good; otherwise bad | the order of owners; half the method verse is missing |
Same reading rule as Rule 19: under 1% to be worth a note, and then only for the confirmation set.

### Result of Rule 20 (13 Nov 2026; 5 charts, 37 events, 1,000 wrong-chart sets)
| Rule | Right | Wrong charts average | Wrong-chart sets as good |
|---|---|---|---|
| polarity_parts | 3 of 10 | 5.7 | 91% |
| polarity_eighth | 13 of 25 | 11.1 | 27% |
Neither is above chance. Neither is used in a reading. Direction rules tried so far: fourteen; one at 1.3% carried by one chart (Rule 18, frozen), one at 10%, twelve at chance. Every rule the reading produced has now been tested on the data we have; nothing more can be learned from these five people.

## Rule 21 — The third-level period, written down BEFORE testing (15 Nov 2026)
Found in a live reading: a year was described from the sub-period alone, a dated event inside it was missed, and the event was then "found" at the third level after the date was told. A fit made after hearing the date is not evidence. The third level therefore goes into the worksheet and into the control test as a pre-stated rule, and is not worded as a prediction until it is confirmed.
| Rule | Source | Statement | Scored on |
|---|---|---|---|
| pd_link | BPHS 46, 61 (third-level periods); link rule ours | the running third-level (pratyantar) lord is strongly linked to the event's area | events dated to the day only |
| adpd_link | same | the sub-period lord AND the third-level lord are both strongly linked | events dated to the day only |
How it will be read: nine third-level lords each link to several areas, so a link somewhere is common; only a score clear of wrong charts on pooled, independently dated events counts. Under 1% to be worth a note, and then only for the confirmation set. Until then the worksheet's three-level table (section 11b) and the register lines `V3.*` carry the evidence word `frozen`.
Reading rule from now on: every year in a timeline is read at all three levels from the table; "the chart lists no area" is said as "the chart is silent on this", never as "this did not happen".

## Rule 22 — A birth time from memory is a window, not a minute (15 Nov 2026)
1. Ask where the time comes from BEFORE building anything. "From memory", "around noon", "in the afternoon" = the doubt is the whole stretch the family can name, in hours if need be.
2. Run `python3 -m engine.rectify scan DATE T0 T1 LAT LON TZ --sex S --stated HH:MM [--events FILE]` over that whole stretch. If the rising sign changes inside it, or the dasha dates move by more than about two months, there is NO single chart yet: say so first, and give only what holds across the stretch (planets in signs, the Moon's sign and star, Saturn's phases from the Moon).
3. A rising sign is not chosen by counting trait questions made up on the spot. Each separating question must quote, for both candidate charts, the worksheet row it rests on, and be written down before it is asked. Character and "manner of speech" questions fit most people and do not count.
4. What narrows a window: a document (hospital record, birth certificate with time, a horoscope cast at birth), a family anchor (before or after a meal, a prayer call, a shift change, daylight), and 10-15 independently dated events through `engine.rectify scan --events`.
5. Until the window is narrowed the reading is limited to step 2's common ground plus period SUBJECTS marked with how far their dates move.

## Rule 23 — Speaking a reading aloud (15 Nov 2026)
In a voice conversation nothing can be computed. Say only what the prepared briefing or worksheet holds; when asked for something it does not hold, say "that needs the engine" and note it. Do not derive placements, do not name a product, a kind of partner or a place from a planet on the spot, and do not keep a running "points" score. Give every period with its age. Explain once that the "subject" of a period is where its main events tend to fall, and that other areas of life carry on.

### First use of Rules 21-23 (15 Nov 2026; one chart, counts only)
- Birth time turned out to be from memory ("somewhere in the afternoon"). Scan of the five-hour stretch: four rising signs, dasha dates up to 13 months apart. Five dated events (one to the day), none collected before the chart was shown: sub-period link 2 of 5 in every stretch (wrong charts average 2.7); third-level link 0 of 1 at the stated minute, 1 of 1 in one later stretch. This separates nothing. The case stays at "verify" with no single chart.
- Seven sealed checking questions scored on the stated-minute chart: 4 right, 2 partly, 1 wrong (71%); one left open (person unsure). Not verified: eight are needed, and the questions were written for one candidate chart only.
- What went wrong in the spoken session, kept as a record: (a) the reading was given on the stated minute after the time was said to be a guess; (b) a rising sign was "settled" by a running count of questions made up on the spot, at least one of them resting on the wrong chart row; (c) years were described from the sub-period alone; (d) a dated event was fitted at the third level after the date was told and called a hit - by the pre-stated rule it is not one on the stated-minute chart; (e) specifics were named that no worksheet line holds. Rules 21-23 are the fix for each.
- Same case, second sitting (15 Nov 2026, counts only): the family anchor "just before lunch, late morning" cut the window to two rising signs. Twelve dated events (two to the day; none collected before the chart was shown): sub-period link 5 of 12 on the stated-minute chart and 6 of 12 on the other candidate, against 6.6 for 400 wrong-chart sets (87% and 71% of wrong charts as good); third-level link 1 of 2 and 2 of 2 against 1.2. Neither candidate beats a wrong chart; the events do not separate the two rising signs. Working chart chosen on the family anchor only, and said so. Lesson kept: when a person's own dated events score at or below wrong charts, say plainly that for this person the period subjects have no shown edge - before any year-by-year walk, past or future.

## Rule 24 — The hybrid reading (owner's instruction, 15 Nov 2026: "if there is no prediction there is no point of astrology")
A reading predicts. Each period statement carries three lines, at all three levels, and each line is labelled by what stands behind it:
1. **Subject** - the areas the running planet is strongly linked to (link test; faint edge in our tests).
2. **Tradition's verdict** - favourable / mixed / difficult by Parashara's sub-period template (BPHS ch. 52-60: house from the lagna, dignity, house from the longer period's planet). Stated as the tradition's call; our tests have so far put such calls at chance, and the reading says so once, at the start, not on every line.
3. **Hold line** (pre-stated here, untested): what is begun in an area while the sub-period lord is strongly linked to that area holds; what is begun in an area it is not linked to does not hold, and endings in that area fall in such periods. Source of the idea: the texts' own timing rule that a result comes in the period of a planet tied to the house (Jataka Parijata 11.51, 12.2-3; BPHS 48) read in the negative; the negative form is ours. In `engine.control` as `hold_rule`, scored on events carrying a "phase".
Every dated forward statement of a hybrid reading goes into the ledger with kind `forward` before it is spoken or sent, so the record decides which of the three lines earns trust. Tool: `python3 -m engine.hybrid`. Before a voice sitting the sheet from this tool is the script (Rule 23).

## Rule 25 — Complete before speaking (owner's hard rule, 17 Nov 2026)
"I need a complete all-aspects-of-life list analysed and kept ready, not partly, so that we do not have to go back and forth again and again."
1. A voice sitting cannot compute. So before any sitting the script must already cover every aspect in `engine/complete.py` (27 at present: self, health in general, education, work and business, partners/staff/opponents, money, debts, investments, property, vehicles, inheritance, father, mother, siblings, friends, marriage, children, abroad, standing, faith, later life, the past, now, age by age, best and hardest periods, predictions, what the chart cannot say).
2. `python3 -m engine.complete SCRIPT.md` must print COMPLETE before the person is told the reading is ready.
3. Where the texts or the chart give nothing on an aspect, the script still has the heading and says so in one line. Silence is stated, never skipped.
4. Each aspect is written at speaking length - what the chart shows, why, what it means in daily life, when by age - so that nothing has to be added on the spot.
5. A new aspect asked for during a sitting is added to `ASPECTS` the same day, so it is never missing again.

## Rule 26 — traditional synthesis mode (21 Nov 2026, owner's instruction)

Owner: the project had lost its predictive capacity — readings had become separate hedged points that did not join the
chart up or predict. Instruction: "do everything needed to fix it". The over-correction is reversed as follows:

1. **Read as a whole.** Every area is judged from all its angles at once (`engine.synthesis.dossier`): house points,
   lord's house, dignity and strength rank, occupants and aspects, lord in the navamsa, the same house from the Moon,
   the significator, house-from-house. The verdict comes from the count, not from one factor.
2. **Join the dots.** `engine.synthesis.connections` states what each planet's rulership flows into ("lord of A in
   house B", BPHS ch. 24 logic) and which areas move together. The reading opens with this picture.
3. **Predict by convergence.** Eight clocks vote monthly per area (Vimshottari main/sub/third level, Yogini, Jaimini
   Chara, Kalachakra, Jupiter–Saturn double transit, Muntha). A window needs at least four agreeing AND must be
   selective (at most about a third of months reach its level). Tone = Parashara's template + transit points.
   Muntha is Tajika — not in the texts the KB has read; marked so. Kalachakra cycle-2 dates rest on our continuation rule.
4. **Calibrate on the person's own past** (`calibrate`): clocks that lit up during the person's real events get weight
   0.5–1.5. Spans of a year or more are flagged untestable — month- or day-dated events are needed.
5. **Speak plainly and specifically.** Firm dated predictions, sourced spouse description (low confidence), joined
   reading. The honest record is said ONCE at the start, not on every line.
6. **Ledger unchanged.** Every dated window is logged (engine.ledger add, kind forward) before it is spoken.

Command: `python3 -m engine.synthesis DATE TIME LAT LON TZ --sex M|F --events SPANS.json --years 12 --out FILE`
(events file stays outside the repo). Voice scripts are built from this sheet and still pass `engine.complete`.

## Rule 27 — balance: the good, the challenge, why and how (22 Nov 2026, owner's HARD RULE)

Owner: readings must not be lists of problems. "It only makes sense in totality, not just problems... it feels like
you're giving bad predictions that dishearten people without touching the why and what and how." Every life-area
section of every reading or script carries four labelled parts, in this order:
**The good** (what genuinely supports the area - always looked for and stated first),
**The challenge** (what works against it, stated plainly, never in harsh classical wording),
**Why** (the chart reason in plain words - which houses, rulers and points, so the person can see the logic),
**How** (what to do with it - practical, the chart's tendency turned into action).
Enforced by `python3 -m engine.complete SCRIPT.md` (fails if any life-area section lacks a part; `--balance` runs the
balance check alone). Exempt: the once-only honest note, method notes, timelines, predictions, quick answers,
never-said. The balance must be real: if an area has little good, say the little there is - never invent.


## Rule 28 (24 Nov 2026) - a written reading explains, it does not list
The owner rejected a bullet-point PDF as too technical. Written readings use the "Your Birth Chart, Explained" style (protocol section 1): a connected "The astrology." paragraph, then "In plain words." prose that walks through each aspect, joins the dots, and gives the good, the challenge, why and how. Checked by `python3 -m engine.complete SOURCE.md --prose` (bullets at most 20% of body lines).

## Audit, 15 Dec 2026 - two errors found while rerunning the owner's chart
1. Strength was quoted from the AstroSage/Raman column in the readings of 17-22 Nov (Sun "strongest", Saturn "second"). By the texts' ratio (BPHS 27.32-33, the column this project quotes) the order is Saturn, Mars, Moon, Jupiter, Sun, Venus, Mercury. Always quote the "Rank" column of worksheet section 9, never the AstroSage column.
2. The Mars-rule verdict said "present but cancelled" when Mars was clear of the lagna lists and present only from the Moon/Venus. engine.analysis.manglik now names the count the verdict rests on (test added).
Also fixed: engine.complete's balance check read only second-level headings, so readings written with "# PART n" headings were not checked; it now reads both levels (test added).

## Audit, 26 Dec 2026 - two register lines that contradicted our own record
1. `D.Mars.marriage` said "present" even when the verdict was "not present by the classical texts". The line now prints the verdict itself.
2. `M.direction` still said the subject of a period has "a faint edge". The stranger tests of 17 and 21 Nov 2026 put it at chance. The line now says so; no reading may quote the five-person edge without that result.
