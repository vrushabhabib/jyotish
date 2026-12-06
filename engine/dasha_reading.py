"""How to READ the periods (dashas): grades, the chart at a period's start, star counts, sign-dasha rules (built 7 Dec 2026).

Every rule cites the verse it comes from, as read in the project's notes:
  - BPHS ch. 50 (kb/sources/bphs/ch46-50.md, ch. 50 section) - rules for the Chara and other sign dashas, applied to the
    Chara table (engine.dashas_extra.chara, as engine/report.py calls it) and the Narayana table
    (engine.dashas_bphs.narayana). The notes said these were "not yet printed beside it - added to the to-do list".
  - BPHS 50.73-83, Brihat Jataka 8.5-7, Phaladeepika 20.56-57 - the grade of a planet's dasha.
  - Brihat Jataka 8.10-11, Jataka Parijata 18.6-9 and 18.14, Phaladeepika 20.59-62 - the chart at the moment a period starts.
  - Phaladeepika 20.23-24, Jataka Parijata 18.25 - sub-periods judged by star count and order in life.
  - Jataka Parijata 2.16-18 with 18.31-32 - the ten states and their period results.
  - Jataka Parijata 18.57-58 (with BPHS 50.88-89 / JP 18.24) - which part of a period gives what.
  - Phaladeepika 20.36-37 - the Moon (and the dasha lord) in transit, for the current period.

Everything here is "tradition, untested": the engine has not checked any of these rules against lived events.
Wherever the verse leaves a choice open, the choice is ours and is marked "convention ours" (CONVENTIONS below).

GUARDRAIL. Nothing about the end of life, its timing or length, bodily complaints, the number or sex of children, or
loss of a spouse. Verses (or clauses of verses) that speak of these are listed in EXCLUDED and are not applied.
"""
from __future__ import annotations
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

from engine.chart import RASHI_NAMES, RASHI_LORD, NAK_LIST, nakshatra_of, rashi_of, dignity, varga_rashi
from engine.analysis import hfrom, sign_at, aspects_sign

_HERE = os.path.dirname(os.path.abspath(__file__))
_RAS = json.load(open(os.path.join(_HERE, "..", "data", "rashis.json")))
_NAK = json.load(open(os.path.join(_HERE, "..", "data", "nakshatras.json")))

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SEVEN = PLANETS[:7]
BENEFIC = {"Moon", "Mercury", "Jupiter", "Venus"}          # JP 2.8-10 natural benefics (see CONVENTIONS)
MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
EXALT_SIGN = {p: _RAS["planets"][p]["exalt"]["rashi"] for p in PLANETS}
EXALT_DEG = {p: (_RAS["planets"][p]["exalt"]["rashi"] - 1) * 30 + _RAS["planets"][p]["exalt"]["deg"] for p in PLANETS}
DEBIL_SIGN = {p: (s + 5) % 12 + 1 for p, s in EXALT_SIGN.items()}
OWN = {p: set(_RAS["planets"][p]["own"]) for p in PLANETS}
FRIENDS = {p: set(_RAS["planets"][p]["friends"]) for p in PLANETS}
ENEMIES = {p: set(_RAS["planets"][p]["enemies"]) for p in PLANETS}
ORDER = _NAK["vimshottari_order"]
MOVABLE, FIXED, DUAL = {1, 4, 7, 10}, {2, 5, 8, 11}, {3, 6, 9, 12}
HEAD_RISING = {3, 5, 6, 7, 8, 11}          # Gemini, Leo, Virgo, Libra, Scorpio, Aquarius
BACK_RISING = {1, 2, 4, 9, 10}             # Aries, Taurus, Cancer, Sagittarius, Capricorn
BOTH_RISING = {12}                         # Pisces
DEEP_ORB = 5.0                             # degrees from the exact exaltation / debilitation point (convention ours)
TITLE = "\n## 23. How to read the periods - grades, start charts, star counts, sign-dasha rules (built 7 Dec 2026)\n"
UNTESTED = "tradition, untested"

CONVENTIONS = [
    "Benefics are Moon, Mercury, Jupiter, Venus; malefics Sun, Mars, Saturn, Rahu, Ketu (JP 2.8-10), without the waning-Moon "
    "or Mercury-with-malefics refinements - convention ours.",
    "Sign-dasha rules use natal sign positions; 'behind it' (BPHS 50.18) is read as the 12th; Parashari planet aspects are "
    "used where a verse says 'aspected' - convention ours.",
    "Obstruction place (BPHS 50.20 names only the movable signs: the 11th). For fixed signs the 9th and for dual signs the "
    "7th are used, the same badhaka count engine.analysis.functional uses - convention ours.",
    "The start and end signs of a sign dasha (BPHS 50.36-41, 50.45-52) are its first and last sub-period signs - convention ours. "
    "'A dasha starting there' in 50.42 is read as the dasha sign itself - convention ours.",
    "Where a verse names a pair ('Moon and Venus', 'Mars and Ketu', BPHS 50.49-52) either one of the pair is enough - convention ours.",
    "Grade (BPHS 50.73-83, BJ 8.5-7): 'deep' means within 5 degrees of the exact exaltation or debilitation point; 'great "
    "strength' is read as not combust; own sign and moolatrikona are put with 'middling'; nodes are not graded - convention ours.",
    "Chart at a period's start (BJ 8.10, JP 18.6-9, PD 20.59): the lord's house is counted from the NATAL lagna; the Moon is "
    "judged from the dasha lord's position at that same moment - convention ours. The lagna at that moment is printed only for reference.",
    "Ten states (JP 2.16-18): 'divisions' read as the navamsa; 'bright rays' read as not combust (and for the Moon, waxing); the "
    "loser of a planetary war (within 1 degree) is the one further south in declination; when several states apply the first in "
    "the order afraid, crippled, oppressed, blazing, at ease, glad, poor, wicked, calm, able is taken as the main one - convention ours.",
    "Parts of a period (JP 18.57-58, BPHS 50.88-89): the period is cut into three equal thirds - convention ours.",
    "Moon in transit (PD 20.36): counted from the dasha lord's transit sign at the same moment - convention ours; the count "
    "from the natal sign is printed beside it.",
]

EXCLUDED = [
    ("BPHS 50.13-16 (clauses)", "malefics in the 5th, 7th and 9th from the dasha sign read as trouble to children, spouse, "
                                "father; and 'bodily and mental pain' - family-harm and bodily wordings not applied"),
    ("BPHS 50.21-23 (clause)", "the bodily wording of the obstruction rule is not printed; grief and confinement are kept"),
    ("BPHS 50.43-44", "a good dasha whose sign is one of the end-of-life houses - not applied"),
    ("BPHS 50.58-63 (clauses)", "loss to children and father, and the bodily wordings for the 6th, 8th and 4th - not applied"),
    ("BPHS 50.66-67", "exalted benefics in the 5th, 7th, 6th giving children and spouse - not applied (children / spouse prediction)"),
    ("BPHS 50.24-28 (clause)", "'children' among the gains - not printed"),
    ("BPHS 47.88-89, 48.2-7 (clauses)", "end-of-life wordings for the 2nd, 7th and 8th lords - not used"),
    ("JP 18.27, 18.31-32 (clause)", "the bodily wording for 'crippled' and for a sign junction - not printed"),
    ("JP 18.33-40", "Utpanna, Adhana, Kshema, Gulika and Shula dashas - end-of-life devices, not built"),
    ("JP 18.54-56; PD 20.31-32, 40, 55, 58", "end of life - not used"),
    ("BJ ch. 6-7", "the chapters on the span of life - not used"),
]


# ------------------------------------------------------------------------------------------------ small helpers
def _sign_of(lon):
    return rashi_of(lon)


def _lord(s):
    return RASHI_LORD[s - 1]


def _rn(s):
    return RASHI_NAMES[s - 1]


def _arc(a, b):
    d = abs((a - b) % 360.0)
    return min(d, 360.0 - d)


_DG = {"exalted": "exalted", "debilitated": "debilitated", "own": "own sign", "friend": "a friend's sign",
       "enemy": "an enemy's sign", "neutral": "a neutral sign"}


def sign_dignity(p, s):
    """Sign-level dignity for any of the nine (nodes from data/rashis.json): exalted/debilitated/own/friend/enemy/neutral."""
    if s == EXALT_SIGN[p]: return "exalted"
    if s == DEBIL_SIGN[p]: return "debilitated"
    if s in OWN[p]: return "own"
    L = _lord(s)
    if L in FRIENDS[p]: return "friend"
    if L in ENEMIES[p]: return "enemy"
    return "neutral"


def _aware(t, tz):
    if t is None: return None
    if t.tzinfo is None: return t.replace(tzinfo=ZoneInfo(tz))
    return t


def _ord(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _d(t):
    return t.strftime("%d %b %Y") if t else "-"


def _now(chart):
    return dt.datetime.now(ZoneInfo(chart["input"]["tz"]))


def _signs(chart):
    return {p: chart["planets"][p]["rashi"] for p in PLANETS}


def _positions_at(chart, when):
    from engine import ephemeris as E
    u = when.astimezone(dt.timezone.utc)
    return E.positions(E.julday(u), chart["input"]["lat"], chart["input"]["lon"])


# ======================================================================================== 1. sign-dasha rules
def obstruction_place(s):
    """BPHS 50.20 for movable signs (11th); 9th for fixed and 7th for dual - convention ours."""
    return sign_at(s, 11 if s in MOVABLE else 9 if s in FIXED else 7)


def sign_dasha_rules(s, signs, start_sign=None, end_sign=None, lord=None):
    """Apply BPHS 50.2-23, 33-72 to dasha sign `s` (1..12). signs = {planet: natal sign}. lord = the sign's lord
    (defaults to the single lord; pass the chosen co-lord for Scorpio / Aquarius). Returns a list of
    {verse, tone ('good'|'hard'|'mixed'), text}."""
    lord = lord or _lord(s)
    at = lambda h: [p for p in PLANETS if signs[p] == sign_at(s, h)]
    ben = lambda ps: [p for p in ps if p in BENEFIC]
    mal = lambda ps: [p for p in ps if p in MALEFIC]
    out = []
    add = lambda v, tone, text: out.append({"verse": v, "tone": tone, "text": text})

    # 50.2-3 strength of the sign's lord
    dg = sign_dignity(lord, signs[lord])
    if dg in ("exalted", "own", "friend"):
        add("BPHS 50.2-3", "good", f"the sign's lord {lord} is strong ({_DG[dg]}): the sign gives its full result")
    elif dg in ("debilitated", "enemy"):
        add("BPHS 50.2-3", "hard", f"the sign's lord {lord} is weak ({_DG[dg]}): the sign gives the reverse of its result")
    # 50.4 malefics in the 8th or the trines
    m = mal(at(5) + at(9) + at(8))
    if m: add("BPHS 50.4", "hard", f"malefic(s) {', '.join(m)} in the 8th or a trine from the dasha sign: sorrow")
    # 50.5 3rd and 6th
    m, b = mal(at(3) + at(6)), ben(at(3) + at(6))
    if m: add("BPHS 50.5", "good", f"malefic(s) {', '.join(m)} in the 3rd/6th from it: victory over rivals")
    if b: add("BPHS 50.5", "hard", f"benefic(s) {', '.join(b)} in the 3rd/6th from it: setbacks against rivals")
    # 50.6 11th
    if at(11): add("BPHS 50.6", "good", f"{', '.join(at(11))} in the 11th from it: gain")
    # 50.6-10 occupants of the sign and the nature of its owner
    occ = at(1); ob, om = ben(occ), mal(occ)
    owner_ben = _lord(s) in BENEFIC
    if occ:
        if owner_ben and ob and om:
            add("BPHS 50.10", "mixed", "a benefic's sign holding both kinds: hardship first, comfort after")
        elif owner_ben and ob:
            add("BPHS 50.6-7", "good", f"a benefic's sign holding benefic(s) {', '.join(ob)}: good")
        elif owner_ben and om:
            add("BPHS 50.7-8", "mixed", f"a benefic's sign holding malefic(s) {', '.join(om)}: good first, hard later")
        elif ob and not om:
            add("BPHS 50.8-9", "mixed", f"a malefic's sign holding benefic(s) {', '.join(ob)}: comfort first, then hard")
        elif om and not ob:
            add("BPHS 50.9", "hard", f"a malefic's sign holding malefic(s) {', '.join(om)}: sorrow throughout")
        else:
            add("BPHS 50.9-10", "mixed", "a malefic's sign holding both kinds: mixed")
    # 50.11-13 the 2nd and 5th; benefic in the 4th, 8th, 9th
    b, m = ben(at(2) + at(5)), mal(at(2) + at(5))
    if b and not m: add("BPHS 50.11", "good", f"benefic(s) {', '.join(b)} in the 2nd/5th from it: favour of those in power, victory")
    if m and not b: add("BPHS 50.11", "hard", f"malefic(s) {', '.join(m)} in the 2nd/5th from it: unfavourable")
    if m and b: add("BPHS 50.13", "mixed", "both kinds in the 2nd/5th from it: mixed")
    for h, good in ((4, "comfort"), (8, "wellbeing"), (9, "growth of merit, help from elders")):
        b, m = ben(at(h)), mal(at(h))
        if b and not m: add("BPHS 50.12", "good", f"benefic(s) {', '.join(b)} in the {_ord(h)} from it: {good}")
        elif m and not b and h != 8: add("BPHS 50.12-13", "hard", f"malefic(s) {', '.join(m)} in the {_ord(h)} from it: the reverse of {good}")
        elif m and b: add("BPHS 50.13", "mixed", f"both kinds in the {_ord(h)} from it: mixed")
    # 50.13-16 (kept clauses): malefic in the 4th loss of place, 10th loss of name; benefic in a kendra gain and victory
    if mal(at(10)): add("BPHS 50.14-15", "hard", f"malefic(s) {', '.join(mal(at(10)))} in the 10th from it: loss of name")
    if mal(at(4)): add("BPHS 50.14-15", "hard", f"malefic(s) {', '.join(mal(at(4)))} in the 4th from it: loss of place")
    kb = ben(at(1) + at(4) + at(7) + at(10))
    if kb: add("BPHS 50.16", "good", f"benefic(s) {', '.join(kb)} in a kendra from it: gain and victory")
    # 50.18 benefic in the sign with benefics behind it
    if ob and ben(at(12)): add("BPHS 50.18", "good", "a benefic in the sign with a benefic behind it (12th): good")
    if om and mal(at(12)) and not ob: add("BPHS 50.18", "hard", "a malefic in the sign with a malefic behind it (12th): the reverse")
    # 50.20-23 obstruction place, and the sign where the lord sits
    ob_s = obstruction_place(s)
    ob_occ = [p for p in PLANETS if signs[p] == ob_s]
    m = [p for p in MALEFIC if signs[p] in (ob_s, signs[lord]) and p != lord]
    if m: add("BPHS 50.21", "hard", f"malefic(s) {', '.join(sorted(m))} in the obstruction place ({_rn(ob_s)}) or the lord's sign: grief, confinement")
    strong = [p for p in ob_occ if sign_dignity(p, ob_s) in ("exalted", "own")]
    if strong: add("BPHS 50.22", "good", f"{', '.join(strong)} exalted or in own sign in the obstruction place: good, money comes")
    if not ob_occ: add("BPHS 50.22", "mixed", f"obstruction place ({_rn(ob_s)}) empty: no result from it")
    if signs["Rahu"] in (ob_s, sign_at(s, 12), sign_at(s, 6), sign_at(s, 8)):
        add("BPHS 50.23", "hard", "Rahu in the obstruction place or the 12th, 6th or 8th from it: great fear, trouble from rulers and rivals")
    # 50.33-35
    if at(2) + at(3) + at(4): add("BPHS 50.33", "good", "planets in the 2nd, 3rd and 4th from it make the dasha good")
    if om and ben(at(2)) and ben(at(12)): add("BPHS 50.34", "good", "a malefic between two benefics (2nd and 12th): good")
    if ben(at(5) + at(9)): add("BPHS 50.35", "good", f"benefic(s) {', '.join(ben(at(5) + at(9)))} in its trines: good")
    # 50.36-41 start and end signs
    def weak_start(x):
        L = _lord(x)
        why = []
        if L in MALEFIC and sign_dignity(L, signs[L]) in ("debilitated", "enemy"): why.append(f"a malefic's sign with weak lord {L}")
        if sign_dignity(L, signs[L]) == "debilitated" and "debilitated" not in " ".join(why): why.append(f"its lord {L} debilitated")
        deb = [p for p in PLANETS if signs[p] in (x, sign_at(x, 5), sign_at(x, 9)) and signs[p] == DEBIL_SIGN[p]]
        if deb: why.append(f"debilitated {', '.join(deb)} in it or its trine")
        return why
    if start_sign and end_sign:
        if _lord(start_sign) in BENEFIC and _lord(end_sign) in BENEFIC:
            add("BPHS 50.36", "good", f"starts ({_rn(start_sign)}) and ends ({_rn(end_sign)}) in benefics' signs: good")
        w = weak_start(start_sign)
        if w: add("BPHS 50.37-41", "hard", f"starting sign {_rn(start_sign)}: {'; '.join(w)} - reversal of fortune, loss of money")
        if signs["Rahu"] == end_sign: add("BPHS 50.46", "hard", "Rahu at the end sign: heavy loss, displacement")
        if signs["Rahu"] == start_sign: add("BPHS 50.47", "hard", "Rahu at the start sign: loss of home")
    # 50.42 Rahu's four signs from Aquarius, Ketu's four from Scorpio
    if s in (11, 12, 1, 2): add("BPHS 50.42", "good", "dasha sign among Rahu's four signs from Aquarius: good")
    if s in (8, 9, 10, 11): add("BPHS 50.42", "good", "dasha sign among Ketu's four signs from Scorpio: good")
    # 50.48-52 12th and 2nd
    if {"Moon", "Venus"} & set(at(12)): add("BPHS 50.48-49", "hard", "Moon/Venus in the 12th from it: anger of those in power")
    if {"Mars", "Ketu"} & set(at(12)): add("BPHS 50.50-51", "hard", "Mars/Ketu in the 12th from it: trouble from fire")
    if {"Moon", "Venus"} & set(at(2)): add("BPHS 50.52", "good", "Moon/Venus in the 2nd from it: authority is given")
    # 50.56-57
    if signs[lord] == EXALT_SIGN[lord]:
        linked = [p for p in BENEFIC if p != lord and (signs[p] == signs[lord] or aspects_sign(p, signs[p], signs[lord]))]
        if linked: add("BPHS 50.56", "good", f"lord {lord} exalted and linked with benefic(s) {', '.join(linked)}: lasting prosperity")
    two = sign_at(s, 2)
    if signs[lord] == two or aspects_sign(lord, signs[lord], two):
        add("BPHS 50.57", "good", f"lord {lord} sits in or aspects the 2nd from the sign: large gain of money")
    # 50.58-63 (kept clauses)
    if at(12): add("BPHS 50.58", "hard", f"{', '.join(at(12))} in the 12th from it: loss of money in its period")
    harsh = [p for p in at(6) + at(8) if p in MALEFIC or signs[p] == DEBIL_SIGN[p]]
    if harsh: add("BPHS 50.61", "hard", f"harsh or debilitated {', '.join(harsh)} in the 6th/8th from it: trouble from rivals and those in power")
    for p in mal(at(4)):
        extra = {"Mars": "fire at home through carelessness", "Sun": "anger of those in power", "Rahu": "theft"}.get(p, "")
        add("BPHS 50.62-63", "hard", f"malefic {p} in the 4th from it: loss of land and house" + (f" ({extra})" if extra else ""))
    # 50.64-72 (kept clauses)
    if signs["Rahu"] == sign_at(s, 10): add("BPHS 50.64", "mixed", "Rahu in the 10th from it: pilgrimage")
    b = ben(at(9) + at(10) + at(11))
    if b: add("BPHS 50.65", "good", f"benefic(s) {', '.join(b)} in the 9th/10th/11th: learning, money, good works, fame")
    if {"Jupiter", "Venus"} & set(occ) or (_lord(s) in BENEFIC and signs[_lord(s)] == s):
        add("BPHS 50.68", "good", "Jupiter, Venus or a benefic lord in the sign: every prosperity")
    ex4 = [p for p in at(4) if signs[p] == EXALT_SIGN[p]] + ([_lord(s)] if _lord(s) in BENEFIC and signs[_lord(s)] == sign_at(s, 4) else [])
    if ex4: add("BPHS 50.69-72", "good", f"{', '.join(ex4)} (exalted, or a benefic lord) in the 4th: vehicles, land, property")
    return out


def sub_sign_rules(sub, signs, lord_sign_of_dasha=None, dasha_lord=None):
    """BPHS 50.24-28 for a sub-period sign."""
    out = []
    add = lambda v, tone, text: out.append({"verse": v, "tone": tone, "text": text})
    occ = [p for p in PLANETS if signs[p] == sub]
    hard = [p for p in occ if p in ("Sun", "Mars", "Rahu", "Saturn")]
    if hard: add("BPHS 50.24", "hard", f"{', '.join(hard)} in the sub-period sign: a fall, anger of those in power")
    tri = (sub, sign_at(sub, 5), sign_at(sub, 9))
    deb = [p for p in PLANETS if signs[p] in tri and signs[p] == DEBIL_SIGN[p]]
    ex = [p for p in PLANETS if signs[p] in tri and signs[p] == EXALT_SIGN[p]]
    if deb: add("BPHS 50.25", "hard", f"debilitated {', '.join(deb)} in the sub-period sign or its trine: danger of setbacks")
    if ex: add("BPHS 50.26", "good", f"exalted {', '.join(ex)} in the sub-period sign or its trine: comfort, headship, money, command")
    if dasha_lord and lord_sign_of_dasha and _lord(lord_sign_of_dasha) in BENEFIC and \
            aspects_sign("Jupiter", signs["Jupiter"], lord_sign_of_dasha) and dasha_lord != "Jupiter":
        add("BPHS 50.27-28", "good", f"dasha lord {dasha_lord} aspected by Jupiter in a benefic's sign: money, good events")
    return out


def _tally(rules):
    g = sum(r["tone"] == "good" for r in rules); h = sum(r["tone"] == "hard" for r in rules)
    m = sum(r["tone"] == "mixed" for r in rules)
    lean = "leans good" if g > h else "leans hard" if h > g else "even"
    return {"good": g, "hard": h, "mixed": m, "lean": lean}


def _co_lord(chart, s):
    try:
        from engine import dashas_bphs as DB
        return DB.lord_of(chart, s)
    except Exception:  # noqa: BLE001
        return _lord(s)


def chara_reading(chart, when=None):
    """BPHS ch. 50 applied to the Chara dasha (engine.dashas_extra.chara, called as engine/report.py calls it)."""
    from engine import dashas_extra as DX
    tz = chart["input"]["tz"]; when = when or _now(chart)
    naive = chart["input"]["local"].replace(tzinfo=None)
    ch = DX.chara(chart["lagna"]["rashi"], {p: d["rashi"] for p, d in chart["planets"].items()}, naive)
    signs = _signs(chart)
    rows = []
    for md in ch["maha"]:
        s = RASHI_NAMES.index(md["sign"]) + 1
        st, en = _aware(md["start"], tz), _aware(md["end"], tz)
        ss = RASHI_NAMES.index(md["antar"][0]["sign"]) + 1; es = RASHI_NAMES.index(md["antar"][-1]["sign"]) + 1
        rules = sign_dasha_rules(s, signs, ss, es, _co_lord(chart, s))
        row = {"sign": s, "sign_name": md["sign"], "start": st, "end": en, "start_sign": ss, "end_sign": es,
               "rules": rules, "tally": _tally(rules), "current": st <= when < en}
        if row["current"]:
            for a in md["antar"]:
                if _aware(a["start"], tz) <= when < _aware(a["end"], tz):
                    asg = RASHI_NAMES.index(a["sign"]) + 1
                    L = _co_lord(chart, s)
                    row["sub"] = {"sign": asg, "sign_name": a["sign"], "start": _aware(a["start"], tz), "end": _aware(a["end"], tz),
                                  "rules": sub_sign_rules(asg, signs, signs[L], L)}
        rows.append(row)
    return {"system": "Chara (K.N. Rao, engine.dashas_extra)", "periods": rows}


def narayana_reading(chart, when=None):
    from engine import dashas_bphs as DB
    when = when or _now(chart)
    signs = _signs(chart)
    rows = []
    for p in DB.narayana(chart)["periods"]:
        sub = DB.narayana_sub(chart, p)
        ss, es = RASHI_NAMES.index(sub[0]["sign_name"]) + 1, RASHI_NAMES.index(sub[-1]["sign_name"]) + 1
        s = p["sign"]
        rules = sign_dasha_rules(s, signs, ss, es, _co_lord(chart, s))
        row = {"sign": s, "sign_name": RASHI_NAMES[s - 1], "start": p["from"], "end": p["to"], "start_sign": ss, "end_sign": es,
               "rules": rules, "tally": _tally(rules), "current": p["from"] <= when < p["to"]}
        if row["current"]:
            for a in sub:
                if a["from"] <= when < a["to"]:
                    asg = RASHI_NAMES.index(a["sign_name"]) + 1
                    L = _co_lord(chart, s)
                    row["sub"] = {"sign": asg, "sign_name": a["sign_name"], "start": a["from"], "end": a["to"],
                                  "rules": sub_sign_rules(asg, signs, signs[L], L)}
        rows.append(row)
    return {"system": "Narayana (PVR ch. 18, engine.dashas_bphs)", "periods": rows}


# ============================================================================================== 2. grades
def grade(p, lon, d9_sign=None, combust=False):
    """BPHS 50.73-83 / BJ 8.5-7 / PD 20.56-57. Returns {grade, direction, mixed, why}."""
    if p in ("Rahu", "Ketu"):
        return {"grade": "not graded", "direction": None, "mixed": False,
                "why": "the verses grade the seven planets (convention ours)"}
    s = _sign_of(lon)
    dg = sign_dignity(p, s)
    d_ex, d_db = _arc(lon, EXALT_DEG[p]), _arc(lon, EXALT_DEG[p] + 180)
    # ascending: moving (in zodiac order) from the debilitation point toward the exaltation point
    direction = "ascending" if (lon - (EXALT_DEG[p] + 180)) % 360 < 180 else "descending"
    d9 = sign_dignity(p, d9_sign) if d9_sign else None
    if s == EXALT_SIGN[p] and d_ex <= DEEP_ORB and not combust:
        g, why = "complete", f"{d_ex:.1f} deg from deep exaltation, not combust (BPHS 50.73-75, BJ 8.5)"
    elif s == EXALT_SIGN[p]:
        g, why = "full", "in its exaltation sign (BPHS 50.76)"
    elif s == DEBIL_SIGN[p] and d_db <= DEEP_ORB:
        g, why = "empty", f"{d_db:.1f} deg from deep debilitation (BPHS 50.82-83, BJ 8.5)"
    elif s == DEBIL_SIGN[p] or (dg == "enemy" and d9 in ("enemy", "debilitated")):
        g, why = "lowest", "debilitated, or in an enemy's sign and division (BPHS 50.80-81, BJ 8.6-7)"
    elif dg in ("friend", "own") or d9 == "exalted":
        g = "middling"
        why = ("in a friend's sign" if dg == "friend" else "in its own sign (own sign put here - convention ours)"
               if dg == "own" else "in its exaltation navamsa") + " (BPHS 50.78-79, BJ 8.6)"
    else:
        g, why = direction, ("moving up from debilitation toward exaltation" if direction == "ascending"
                             else "moving down from exaltation toward debilitation") + " (BPHS 50.77, 50.81-83; PD 20.56)"
    mixed = combust or (dg in ("exalted", "own", "friend") and d9 in ("enemy", "debilitated"))
    return {"grade": g, "direction": direction, "mixed": mixed, "why": why}


GRADE_RESULT = {
    "complete": "authority and lasting wealth", "full": "much prosperity", "middling": "money, moderate gains",
    "ascending": "rising results", "descending": "falling results", "lowest": "fear and sorrow", "empty": "loss",
    "not graded": "-",
}


def _planet_grade(chart, p):
    d = chart["planets"][p]
    return grade(p, d["lon"], d.get("D9"), bool(d.get("combust")))


# ========================================================================================= 3. start charts
def judge_start(lord, pos, natal_lagna):
    """BJ 8.10-11, JP 18.6-9 & 14, PD 20.59. pos = {planet: sidereal lon} at the start moment (may also hold 'Lagna')."""
    ls = _sign_of(pos[lord]); ms = _sign_of(pos["Moon"])
    house = hfrom(ls, natal_lagna)
    lord_ok = house in (1, 3, 6, 10, 11)
    nav = varga_rashi(pos[lord], 9)
    div_ok = _lord(nav) in FRIENDS[lord] or _lord(nav) in BENEFIC
    from_lord = hfrom(ms, ls)
    moon_ok = (_lord(ms) in FRIENDS[lord] or ms == EXALT_SIGN[lord] or from_lord in (3, 6, 10, 11, 5, 9, 7))
    in_lagna = [p for p in PLANETS if p not in (lord,) and _sign_of(pos[p]) == natal_lagna and (p in FRIENDS[lord] or p in BENEFIC)]
    good = lord_ok + moon_ok
    verdict = "good" if good == 2 else "mixed" if good == 1 else "hard"
    moon_lord = _lord(ms)
    bj11 = {"Moon": "honour and money", "Mars": "trouble through the partner", "Mercury": "learning, friends, money",
            "Sun": "work in forts, forests, farming", "Venus": "good food", "Saturn": "a difficult partner",
            "Jupiter": "honour, money, comfort"}[moon_lord]
    return {"lord_sign": ls, "lord_house": house, "lord_ok": lord_ok, "lord_division_ok": div_ok,
            "moon_sign": ms, "moon_from_lord": from_lord, "moon_ok": moon_ok, "verdict": verdict,
            "moon_sign_result": bj11, "house_that_grows": hfrom(ms, natal_lagna), "friend_or_benefic_in_lagna": in_lagna,
            "lagna_at_moment": _sign_of(pos["Lagna"]) if "Lagna" in pos else None}


def start_chart(chart, lord, start):
    pos = {k: v["lon"] for k, v in _positions_at(chart, start).items()}
    r = judge_start(lord, pos, chart["lagna"]["rashi"])
    r["start"] = start
    return r


# ============================================================================================ 4. star counts
def star_number(lord, birth_star_lord):
    """1..9: which star (counted from the birth star, which is 1st) this planet rules; lords repeat every 9 stars."""
    return (ORDER.index(lord) - ORDER.index(birth_star_lord)) % 9 + 1


STAR_NAMES = {1: "birth", 2: "wealth", 3: "danger", 4: "wellbeing", 5: "obstacle", 6: "achieving", 7: "hard", 8: "friend",
              9: "great friend"}


def star_judgement(lord, birth_star_lord, moon_sign):
    n = star_number(lord, birth_star_lord)
    notes = []
    tone = "neutral"
    if n in (3, 5, 7):
        tone = "hard"; notes.append(f"lord of the {_ord(n)} star from the birth star: hard sub-period (PD 20.23)")
    if n in (2, 4, 6, 8, 9):
        tone = "good"; notes.append(f"lord of the {_ord(n)} ('{STAR_NAMES[n]}') star: prosperity (JP 18.25)")
    if lord == _lord(sign_at(moon_sign, 8)):
        tone = "hard" if tone != "good" else "mixed"
        notes.append("lord of the 8th from the birth sign: hard sub-period (PD 20.23)")
    if lord in MALEFIC:
        notes.append("a harsh planet: hard sub-period (PD 20.23)")
        tone = "hard" if tone == "neutral" else ("mixed" if tone == "good" else tone)
    return {"star": n, "name": STAR_NAMES[n], "tone": tone, "notes": notes}


def order_in_life(lord, index):
    """PD 20.24: Saturn's dasha as the 4th, Jupiter's as the 6th, Mars's or Rahu's as the 5th are hard (index 1-based)."""
    return (lord == "Saturn" and index == 4) or (lord == "Jupiter" and index == 6) or (lord in ("Mars", "Rahu") and index == 5)


# ============================================================================================= 5. ten states
STATE_RESULT = {
    "blazing": "rule, money, fame", "at ease": "good conduct, comfort", "glad": "favour, prosperity",
    "calm": "enthusiasm, steadiness", "able": "learning, success", "oppressed": "fear from thieves, rivals, authority",
    "poor": "want", "wicked": "mental strain", "afraid": "fear", "crippled": "grief",
}
STATE_ORDER = ["afraid", "crippled", "oppressed", "blazing", "at ease", "glad", "poor", "wicked", "calm", "able"]


def ten_states(p, lon, d9_sign, combust=False, war_loser=False, waxing=True):
    """JP 2.16-18 for one of the seven planets. Returns {states, main, result}."""
    s = _sign_of(lon); dg = sign_dignity(p, s); deg = lon % 30
    mool = _RAS["planets"][p]["mool"]
    st = []
    if s == DEBIL_SIGN[p]: st.append("afraid")
    if combust: st.append("crippled")
    if war_loser: st.append("oppressed")
    if s == EXALT_SIGN[p] or (s == mool["rashi"] and mool["from"] <= deg <= mool["to"]): st.append("blazing")
    if s in OWN[p] and "blazing" not in st: st.append("at ease")
    if dg == "friend": st.append("glad")
    if dg == "enemy" or (d9_sign and sign_dignity(p, d9_sign) == "enemy"): st.append("poor")
    if d9_sign and _lord(d9_sign) in MALEFIC: st.append("wicked")
    if d9_sign and _lord(d9_sign) in BENEFIC: st.append("calm")
    if not combust and (p != "Moon" or waxing): st.append("able")
    st = sorted(set(st), key=STATE_ORDER.index)
    main = st[0] if st else None
    return {"states": st, "main": main, "result": STATE_RESULT.get(main, "-")}


def _war_losers(chart):
    five = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    P = chart["planets"]; out = set()
    for i, a in enumerate(five):
        for b in five[i + 1:]:
            if _arc(P[a]["lon"], P[b]["lon"]) < 1:
                da, db = P[a].get("declination", 0), P[b].get("declination", 0)
                out.add(a if da < db else b)
    return out


def chart_states(chart):
    P = chart["planets"]; losers = _war_losers(chart)
    waxing = (P["Moon"]["lon"] - P["Sun"]["lon"]) % 360 < 180
    return {p: ten_states(p, P[p]["lon"], P[p].get("D9"), bool(P[p].get("combust")), p in losers, waxing) for p in SEVEN}


# ============================================================================================ 6. parts of a period
def rising_type(s):
    return "head-rising" if s in HEAD_RISING else "back-rising" if s in BACK_RISING else "both-ways"


def period_parts(p, sign, house, aspecting, start=None, end=None):
    """JP 18.57-58: malefic - dignity at the start, house in the middle, aspects at the end; benefic - house, sign, aspects.
    Plus BPHS 50.88-89 / JP 18.24: head-rising sign gives at the start, back-rising at the end, both-ways throughout."""
    dg = sign_dignity(p, sign)
    asp = ", ".join(aspecting) if aspecting else "no planet"
    if p in MALEFIC:
        parts = [f"its dignity ({dg} sign)", f"its house ({house})", f"the aspects on it ({asp})"]
    else:
        parts = [f"its house ({house})", f"its sign ({dg} sign)", f"the aspects on it ({asp})"]
    rt = rising_type(sign)
    when_ = {"head-rising": "the start", "back-rising": "the end", "both-ways": "the middle / throughout"}[rt]
    out = {"parts": parts, "rising": rt, "gives_most_at": when_}
    if start and end:
        third = (end - start) / 3
        out["thirds"] = [(start + third * i, start + third * (i + 1)) for i in range(3)]
    return out


def _chart_parts(chart, p, start=None, end=None):
    d = chart["planets"][p]
    asp = [q for q in PLANETS if q != p and aspects_sign(q, chart["planets"][q]["rashi"], d["rashi"])]
    return period_parts(p, d["rashi"], d["bhava"], asp, start, end)


# ============================================================================================ 7. Moon in transit
def moon_vs_lord(lord, moon_sign, lord_sign):
    """PD 20.36: good when the transit Moon is in the lord's exaltation or a friend's sign, or the 3rd, 6th, 10th, 11th,
    a trine or the 7th from the lord."""
    h = hfrom(moon_sign, lord_sign)
    why = []
    if moon_sign == EXALT_SIGN[lord]: why.append("the lord's exaltation sign")
    if _lord(moon_sign) in FRIENDS[lord]: why.append("a friend's sign")
    if h in (3, 6, 10, 11, 5, 9, 7): why.append(f"the {_ord(h)} from the lord")
    return {"house_from_lord": h, "good": bool(why), "why": why}


def lord_transit(lord, sign, retro=False):
    """PD 20.37: dasha lord in transit debilitated or in an enemy's sign: hardship; own or exaltation, or retrograde: comfort."""
    dg = sign_dignity(lord, sign)
    if dg in ("own", "exalted") or retro: return "comfort"
    if dg in ("debilitated", "enemy"): return "hardship"
    return "neutral"


# ================================================================================================== analyse
def _current_next(mahas, when):
    cur = next((i for i, m in enumerate(mahas) if m["start"] <= when < m["end"]), None)
    return cur, (cur + 1 if cur is not None and cur + 1 < len(mahas) else None)


def analyse(chart, when=None):
    tz = chart["input"]["tz"]
    when = _aware(when, tz) if when else _now(chart)
    signs = _signs(chart)
    mahas = chart["dasha"]["maha"]
    bsl = NAK_LIST[nakshatra_of(chart["planets"]["Moon"]["lon"])[0] - 1]["lord"]
    moon_sign = chart["planets"]["Moon"]["rashi"]
    grades = {p: _planet_grade(chart, p) for p in PLANETS}
    states = chart_states(chart)
    cur, nxt = _current_next(mahas, when)
    bad_house_lords = {_lord(sign_at(chart["lagna"]["rashi"], h)) for h in (6, 8, 12)}

    maha_rows = []
    for i, m in enumerate(mahas):
        L = m["lord"]
        hard = []
        if order_in_life(L, i + 1): hard.append(f"{L}'s dasha as number {i + 1} in life (PD 20.24)")
        if L in SEVEN and chart["planets"][L]["deg"] > 29: hard.append("at the very end of a sign (PD 20.24)")
        if L in bad_house_lords: hard.append("lord of a bad house (6th, 8th or 12th) (PD 20.24)")
        row = {"index": i + 1, "lord": L, "start": m["start"], "end": m["end"], "grade": grades[L],
               "star": star_judgement(L, bsl, moon_sign), "order_hard": hard,
               "start_chart": start_chart(chart, L, m["start"]),
               "parts": _chart_parts(chart, L, m["start"], m["end"]),
               "state": states.get(L), "current": i == cur, "next": i == nxt}
        if i in (cur, nxt):
            row["antar"] = []
            for a in m.get("antar", []):
                A = a["lord"]
                ar = {"lord": A, "start": a["start"], "end": a["end"], "grade": grades[A],
                      "star": star_judgement(A, bsl, moon_sign), "current": a["start"] <= when < a["end"],
                      "start_chart": start_chart(chart, A, a["start"])}
                row["antar"].append(ar)
        maha_rows.append(row)

    transit = None
    if cur is not None:
        pos = _positions_at(chart, when)
        L = mahas[cur]["lord"]
        ms, lsg = _sign_of(pos["Moon"]["lon"]), _sign_of(pos[L]["lon"])
        transit = {"when": when, "lord": L, "moon_sign": ms, "lord_sign": lsg,
                   "moon": moon_vs_lord(L, ms, lsg),
                   "moon_from_natal_lord": hfrom(ms, signs[L]),
                   "lord_transit": lord_transit(L, lsg, pos[L]["speed"] < 0 and L not in ("Rahu", "Ketu"))}
        ca = next((a for a in mahas[cur].get("antar", []) if a["start"] <= when < a["end"]), None)
        if ca:
            A = ca["lord"]; asg = _sign_of(pos[A]["lon"])
            transit["antar"] = {"lord": A, "lord_sign": asg, "moon": moon_vs_lord(A, ms, asg)}

    out = {"when": when, "birth_star_lord": bsl, "grades": grades, "states": states, "maha": maha_rows,
           "current_index": cur, "next_index": nxt, "transit": transit,
           "conventions": CONVENTIONS, "excluded": EXCLUDED, "status": UNTESTED}
    for key, fn in (("chara", chara_reading), ("narayana", narayana_reading)):
        try:
            out[key] = fn(chart, when)
        except Exception as e:  # noqa: BLE001 - a sign-dasha failure must not stop the rest
            out[key] = {"error": str(e), "periods": []}
    return out


# ================================================================================================== findings
def _rules_text(rules, n=4):
    return "; ".join(f"{r['text']} ({r['verse']})" for r in rules[:n])


def findings(chart, when=None):
    a = analyse(chart, when)
    out = []
    add = lambda id_, part, text: out.append({"id": "DR." + id_, "part": part, "weight": "note", "text": text + f" - {UNTESTED}.",
                                               "rule": "dasha_reading"})
    for key, part in (("current", 5), ("next", 12)):
        idx = a["current_index"] if key == "current" else a["next_index"]
        if idx is None: continue
        m = a["maha"][idx]; L = m["lord"]; g = m["grade"]; sc = m["start_chart"]
        add(f"grade.maha.{key}", part,
            f"{L} mahadasha ({_d(m['start'])} - {_d(m['end'])}): grade '{g['grade']}' - {g['why']}; the texts give "
            f"{GRADE_RESULT[g['grade']]}" + (" (mixed: combust or in a hostile navamsa, PD 20.56-57)" if g["mixed"] else ""))
        add(f"start.maha.{key}", part,
            f"At the start of the {L} mahadasha {L} was in house {sc['lord_house']} from the natal lagna and the Moon in "
            f"{_rn(sc['moon_sign'])} ({_ord(sc['moon_from_lord'])} from {L}): start chart {sc['verdict']} (BJ 8.10, JP 18.6-9, PD 20.59); "
            f"Moon's sign at the start: {sc['moon_sign_result']} (BJ 8.11); natal house {sc['house_that_grows']} is the one that grows (JP 18.14)")
        st = m["star"]
        add(f"star.maha.{key}", part, f"{L} rules the {_ord(st['star'])} star from the birth star ('{st['name']}'): "
            + ("; ".join(st["notes"]) or "no star-count rule applies") + (("; " + "; ".join(m["order_hard"])) if m["order_hard"] else ""))
        if m.get("state"):
            add(f"state.maha.{key}", part, f"{L}'s state (JP 2.16-18): {m['state']['main']} - period result {m['state']['result']} (JP 18.31-32)")
        pp = m["parts"]
        add(f"parts.maha.{key}", part, f"{L} period: start gives {pp['parts'][0]}, middle {pp['parts'][1]}, end {pp['parts'][2]} "
            f"(JP 18.57-58); {L} in a {pp['rising']} sign gives most at {pp['gives_most_at']} (BPHS 50.88-89)")
        ants = m.get("antar", [])
        if key == "current":
            ants = [x for x in ants if x["current"]] + [x for x in ants if x["start"] > a["when"]][:1]
        else:
            ants = ants[:1]
        for k, x in enumerate(ants):
            tag = f"{key}.{'now' if x.get('current') else 'next'}"
            add(f"antar.{tag}", part if not x.get("current") else 5,
                f"{L}-{x['lord']} ({_d(x['start'])} - {_d(x['end'])}): grade '{x['grade']['grade']}'; {x['lord']} rules the "
                f"{_ord(x['star']['star'])} star - {x['star']['tone']} ({'; '.join(x['star']['notes']) or 'no star rule'}); "
                f"start chart {x['start_chart']['verdict']} (BJ 8.10)")
    t = a["transit"]
    if t:
        mv = t["moon"]
        add("moon_transit", 5, f"Moon in transit in {_rn(t['moon_sign'])}, {_ord(mv['house_from_lord'])} from the transit {t['lord']}: "
            + ("good - " + ", ".join(mv["why"]) if mv["good"] else "trouble") + f" (PD 20.36); {t['lord']} in transit: "
            f"{t['lord_transit']} (PD 20.37)")
    for key, label in (("chara", "Chara"), ("narayana", "Narayana")):
        rows = a.get(key, {}).get("periods", [])
        cur = next((i for i, r in enumerate(rows) if r["current"]), None)
        for j, tag, part in ((cur, "current", 5), (cur + 1 if cur is not None else None, "next", 12)):
            if j is None or j >= len(rows): continue
            r = rows[j]
            txt = (f"{label} dasha of {r['sign_name']} ({_d(r['start'])} - {_d(r['end'])}): BPHS ch. 50 rules {r['tally']['good']} good, "
                   f"{r['tally']['hard']} hard, {r['tally']['mixed']} mixed ({r['tally']['lean']}). " + _rules_text(r["rules"]))
            if r.get("sub") and r["sub"]["rules"]:
                txt += f". Sub-period {r['sub']['sign_name']}: " + _rules_text(r["sub"]["rules"], 3)
            add(f"{key}.{tag}", part, txt + ". Weigh with transits (BPHS 50.17)")
    return out


# ================================================================================================== markdown
def markdown(chart, when=None):
    a = analyse(chart, when)
    L = [TITLE]
    L.append(f"Everything below is {UNTESTED}: rules as the texts give them, not yet checked against lived events. "
             f"Reading date {_d(a['when'])}. Birth star lord {a['birth_star_lord']}.\n")
    L.append("### 23a. Grade of each mahadasha (BPHS 50.73-83, BJ 8.5-7, PD 20.56-57), star count (PD 20.23-24, JP 18.25), "
             "ten states (JP 2.16-18, 18.31-32)\n")
    L.append("| # | Dasha | From - to | Grade | Star from birth star | Order / bad-house (PD 20.24) | State (JP) |")
    L.append("|---|---|---|---|---|---|---|")
    for m in a["maha"]:
        mark = " **(now)**" if m["current"] else " (next)" if m["next"] else ""
        st = m["state"]
        L.append(f"| {m['index']} | {m['lord']}{mark} | {_d(m['start'])} - {_d(m['end'])} | {m['grade']['grade']}"
                 f"{' (mixed)' if m['grade']['mixed'] else ''} | {m['star']['star']} {m['star']['name']} - {m['star']['tone']} | "
                 f"{'; '.join(m['order_hard']) or '-'} | {(st['main'] + ': ' + st['result']) if st else '-'} |")
    L.append("\nGrade meaning (BPHS 50.73-83): " + "; ".join(f"{k} - {v}" for k, v in GRADE_RESULT.items() if k != "not graded") + ".\n")

    L.append("### 23b. Chart at the start of each mahadasha (BJ 8.10-11, JP 18.6-9 & 14, PD 20.59)\n")
    L.append("Good when the lord is then in the lagna or the 3rd, 6th, 10th or 11th (from the natal lagna - convention ours), and "
             "the Moon is in the lord's friend's or exaltation sign or the 3rd, 6th, 10th, 11th, a trine or the 7th from it.\n")
    L.append("| Dasha | Starts | Lord in house | Moon sign (from lord) | Verdict | Moon's sign gives (BJ 8.11) | Natal house that grows |")
    L.append("|---|---|---|---|---|---|---|")
    for m in a["maha"]:
        s = m["start_chart"]
        L.append(f"| {m['lord']} | {_d(m['start'])} | {s['lord_house']} ({_rn(s['lord_sign'])}) | {_rn(s['moon_sign'])} ({s['moon_from_lord']}) | "
                 f"{s['verdict']} | {s['moon_sign_result']} | {s['house_that_grows']} |")
    L.append("\nThe first period starts at birth, so its start chart is the birth chart itself.\n")

    L.append("### 23c. Sub-periods of the current and next mahadasha\n")
    L.append("| Sub-period | From - to | Grade | Star (PD 20.23 / JP 18.25) | Start chart |")
    L.append("|---|---|---|---|---|")
    for m in a["maha"]:
        for x in m.get("antar", []):
            L.append(f"| {m['lord']}-{x['lord']}{' **(now)**' if x['current'] else ''} | {_d(x['start'])} - {_d(x['end'])} | "
                     f"{x['grade']['grade']} | {x['star']['star']} {x['star']['name']} - {x['star']['tone']} | {x['start_chart']['verdict']} |")

    L.append("\n### 23d. Which part of a period gives what (JP 18.57-58; BPHS 50.88-89, JP 18.24)\n")
    for m in a["maha"]:
        if not (m["current"] or m["next"]): continue
        p = m["parts"]
        th = p.get("thirds", [])
        rng = [f"{_d(x)} - {_d(y)}" for x, y in th] if th else ["", "", ""]
        L.append(f"- **{m['lord']}**: start ({rng[0]}) {p['parts'][0]}; middle ({rng[1]}) {p['parts'][1]}; end ({rng[2]}) "
                 f"{p['parts'][2]}. Sign is {p['rising']}: gives most at {p['gives_most_at']}.")

    t = a["transit"]
    if t:
        L.append("\n### 23e. Moon in transit and the dasha lord (PD 20.36-37)\n")
        mv = t["moon"]
        L.append(f"On {_d(t['when'])} the Moon is in {_rn(t['moon_sign'])}, {_ord(mv['house_from_lord'])} from {t['lord']} in transit "
                 f"({_rn(t['lord_sign'])}; {_ord(t['moon_from_natal_lord'])} from natal {t['lord']}): "
                 + ("good (" + ", ".join(mv["why"]) + ")" if mv["good"] else "trouble") + f". {t['lord']} in transit: {t['lord_transit']}.")
        if t.get("antar"):
            av = t["antar"]["moon"]
            L.append(f" From the sub-lord {t['antar']['lord']}: {_ord(av['house_from_lord'])} - {'good' if av['good'] else 'trouble'}.")
        L.append("The Moon changes sign every two to two and a half days, so this line is for the day only.\n")

    for key, label in (("chara", "23f. Chara dasha"), ("narayana", "23g. Narayana dasha")):
        d = a.get(key, {})
        L.append(f"\n### {label} read by BPHS ch. 50 (50.2-23, 33-72; sub-period 50.24-28)\n")
        if d.get("error"):
            L.append(f"Not available: {d['error']}\n"); continue
        L.append("| Sign | From - to | Starts / ends in | Good | Hard | Mixed | Lean |")
        L.append("|---|---|---|---|---|---|---|")
        for r in d["periods"]:
            L.append(f"| {r['sign_name']}{' **(now)**' if r['current'] else ''} | {_d(r['start'])} - {_d(r['end'])} | "
                     f"{_rn(r['start_sign'])} / {_rn(r['end_sign'])} | {r['tally']['good']} | {r['tally']['hard']} | "
                     f"{r['tally']['mixed']} | {r['tally']['lean']} |")
        cur = next((i for i, r in enumerate(d["periods"]) if r["current"]), None)
        for j in ([cur, cur + 1] if cur is not None else []):
            if j >= len(d["periods"]): continue
            r = d["periods"][j]
            L.append(f"\n**{r['sign_name']}** ({'now' if j == cur else 'next'}):")
            L += [f"- {x['tone']}: {x['text']} ({x['verse']})" for x in r["rules"]]
            if r.get("sub"):
                L.append(f"- sub-period {r['sub']['sign_name']} ({_d(r['sub']['start'])} - {_d(r['sub']['end'])}): "
                         + ("; ".join(f"{x['text']} ({x['verse']})" for x in r["sub"]["rules"]) or "no sub-period rule applies"))
        L.append("\nA count of rules is not a verdict; BPHS 50.17 says to weigh the birth and transit positions together.")

    L.append("\n### 23h. Conventions that are ours\n")
    L += [f"- {c}" for c in CONVENTIONS]
    L.append("\n### 23i. Verses not applied (project guardrail)\n")
    L += [f"- {v}: {why}" for v, why in EXCLUDED]
    return "\n".join(L) + "\n"


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) < 5:
        print("usage: python3 -m engine.dasha_reading DATE TIME LAT LON TZ"); return 2
    from engine.chart import build_chart
    c = build_chart(argv[0], argv[1], float(argv[2]), float(argv[3]), argv[4])
    print(markdown(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
