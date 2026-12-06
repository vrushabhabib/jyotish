"""Chart extras (built 7 Dec 2026): strength grades, temperament, transit refinements and descriptive lookups.

Every rule is taken from the project's own reading notes in kb/sources/** and names its verse. Where the notes leave
a choice open, the choice made here is marked "convention ours".

    transit_now(chart, day)        PD 26.2, 26.25, 26.26-29, 26.30-32, 26.41; BJ 22.6; JP 2.82   transit refinements
    avoid_days(chart, day)         BPHS 70.21                       days to avoid by the Moon's own table
    karaka_houses(chart, day)      BPHS 70.24-30, 70.33             3rd from Mars, 4th from Mercury, 5th from Jupiter
    kakshya_now(chart, day)        PD 23.16-19 (engine/ashtakavarga.transit_score)   eighth-part of the sign now
    temperament(chart, day)        BPHS 76.2-17 (elements from BPHS 3.20)            element and the dasha's "lustre"
    gunas(chart)                   BPHS 77.1-10 (qualities from BPHS 3.22)           the three qualities
    gunas_match(chart_a, chart_b)  BPHS 77.11-13                    "steady only when alike in qualities"
    graded_dignities(chart)        BPHS 6.42-51, 11.11, 36.38-39, 41.18-34; PD 3.1-2, 3.7-10; JP 1.44-46, 7.110
    vimshopaka_combined(chart)     BPHS 7.17-27 (engine/classical.vimshopaka) + 7.28-32 (distance from the Sun)
    with_father(child, father)     BPHS 70.15-18; JP 13.52-57 (non-bereavement parts only)
    lookups(chart)                 BJ 14, 16-19; PD 8, 9, 18; JP 8; Chamatkara Chintamani; Bhrigu Sutram (pointers)
    exposed(chart)                 bhava bala, houses from the Sun, D40/D45 signs (BPHS 7.1-8)
    argala_refined(chart)          BPHS 31.4, 31.6, 31.8, 31.11 on top of engine/parashara_extra.argala

Guardrail: nothing on the end of life, length of life, ill health, or the number or sex of children. The verses set
aside for that reason are listed in EXCLUDED and printed with the section. Copied descriptions pass through _scrub(),
which drops any clause that carries such a wording.
"""
from __future__ import annotations
import datetime as dt
import os
import re
import sys
from engine import ephemeris as E
from engine.chart import (build_chart, RASHI_NAMES, RASHI_LORD, NAK_LIST, varga_rashi, RAS, PLANET_ORDER,
                          COMBUST_ORB, dignity as _dignity)
from engine.analysis import View, hfrom, sign_at, aspects_sign, SEVEN, house_table, arudhas
from engine.ashtakavarga import ashtakavarga, transit_score
from engine.classical import vimshopaka
from engine.shadbala import shadbala, bhava_bala
from engine.parashara_extra import argala as _argala, NINE, BENEFIC, MALEFIC
from engine import transits as TR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, "kb", "sources")
HEADER = "\n## 24. Strength grades, temperament, transit refinements and lookups (built 7 Dec 2026)\n"
NAK_NAMES = [n["name"] for n in NAK_LIST]

EXCLUDED = [
    ("BPHS 70.7-14", "timing of hardship to the father from the 9th from the Sun by the method of 70.5-6 - bereavement timing, not used"),
    ("BPHS 70.22-23", "timing for the mother from the 4th from the Moon - not used"),
    ("BPHS 70.31-32", "a count of children from the points - not used"),
    ("BPHS 70.37-42", "the 8th from Saturn and totals as ages of trouble - life-span material, not used"),
    ("PD 26.26-29", "the danger wordings attached to the sensitive stars - only 'a malefic there is unfavourable' is kept"),
    ("PD 26.33-34", "the hard combinations of transit - danger wordings, not used"),
    ("BPHS 76.15", "one health wording in the 'air' lustre - left out"),
    ("JP 8.46-47", "the wording for a planet seen by a malefic - left out; only the pointer is given"),
    ("BJ 14, PD 18.2", "two birth / family-label wordings for Moon pairs - left out as the notes bracket them"),
    ("PD 8 cells", "clauses on length of life, ill health and number of children - dropped clause by clause"),
]
CONVENTIONS = [
    "Transit positions are taken at 06:30 UT (12:00 IST) of the given day, as engine/transits does.",
    "PD 26.30 aspects: sign aspects of the seven planets (graha drishti of engine/analysis); the nodes do not aspect; "
    "natural benefics Jupiter, Venus, Mercury, Moon; enemies from data/rashis.json.",
    "PD 26.30-32 precedence: dignity (26.31-32) is weighed before aspect (26.30).",
    "Eclipse test: syzygy within 15 days of the day, Sun within 18 degrees of a node (solar) or 12 (lunar) - "
    "approximate, confirm against an eclipse table.",
    "'Many points' = 5 or more, 'few' = 3 or fewer, from JP 10.3-9; 'many blanks' in the Moon's table (BPHS 70.21) "
    "= 3 points or fewer.",
    "Strongest planet = first in the engine's shadbala order (by ratio to required strength); co-strongest = within "
    "0.05 of its ratio.",
    "Graded dignities: a 'good division' = the planet's own or exaltation sign in that division (BPHS 6.52); the ten "
    "divisions of PD 3.1-2; the arudha-kendra-lord clause of 6.52 is not applied.",
    "Second Vimshopaka measure on the same 0-20 scale and the same grade bands (7.26-27) as the first.",
    "Argala: obstruction counts only when the obstructors are neither fewer nor weaker (sum of shadbala rupas); a node "
    "takes the strength of its sign lord; for the nodes the houses are counted in reverse (reading ours of 31.6).",
]

GUARD = re.compile(
    r"\b(death|dead|die[sd]?|dying|widow\w*|illness\w*|ill|ailments?|sick\w*|diseases?|sons?|daughters?|"
    r"long[- ]lived|long life|span|childless\w*|wounds?|wounded|fevers?|limbs?|weak sight|poor sight|night-blind|"
    r"bleary-eyed)\b|\b(eye|stomach|ear|mouth|bowel) trouble|\b(few|many|no|without)\s+(children|child)\b|"
    r"\bchildren\b[^,;]*\b(few|many)\b", re.I)


def _scrub(text):
    """Drop bracketed (unused) wordings and any clause that carries a guardrail wording."""
    if not text:
        return text
    t = re.sub(r"\s*\[[^\]]*\]", "", text).replace("**", "").strip()
    parts = re.split(r"(?<=[,;])\s+", t)
    kept = [p for p in parts if not GUARD.search(p)]
    out = " ".join(kept).strip().rstrip(",;").strip()
    if len(kept) < len(parts):
        out = (out + " " if out else "") + "(some words left out: guardrail)"
    return out


def _day(day):
    if day is None:
        return dt.date.today()
    if isinstance(day, dt.datetime):
        return day.date()
    if isinstance(day, str):
        return dt.date.fromisoformat(day)
    return day


def _jd(day):
    return E.julday(dt.datetime(day.year, day.month, day.day, 6, 30))


def _star(lon):
    return int((lon % 360.0) // (360.0 / 27)) + 1


def _sb(chart):
    """Shadbala for a built chart, or None when the chart carries no birth data."""
    try:
        i = chart["input"]
        off = i["local"].utcoffset().total_seconds() / 3600.0
        return shadbala(i["date"], i["time"][:5], i["lat"], i["lon"], off)
    except Exception:                                       # noqa: BLE001
        return None


def _strong_word(dig):
    return dig.startswith("Exalted") or dig in ("Own sign", "Moolatrikona")


# ============================================================================================================
# 1. Transit refinements
# ============================================================================================================
# PD 26.2: good places counted from the birth Moon; "every planet in the 11th"; nodes "like the Sun".
GOOD = {"Sun": {3, 6, 10, 11}, "Moon": {1, 3, 6, 7, 10, 11}, "Mars": {3, 6, 11}, "Saturn": {3, 6, 11},
        "Mercury": {2, 4, 6, 8, 10, 11}, "Jupiter": {2, 5, 7, 9, 11}, "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12}}
GOOD["Rahu"] = GOOD["Ketu"] = GOOD["Sun"]
# PD 26.25 = BJ 22.6 = JP 2.82: which third of the sign a planet gives in (Rahu "throughout" only in PD 26.25).
THIRD = {"Sun": "first", "Mars": "first", "Jupiter": "middle", "Venus": "middle", "Moon": "last", "Saturn": "last",
         "Mercury": "throughout", "Rahu": "throughout"}
NAT_BEN = {"Jupiter", "Venus", "Mercury", "Moon"}


def _syzygies(day, span=15):
    """New and full moons within `span` days of the day, with an approximate eclipse flag (convention ours)."""
    jd0 = _jd(day)
    el = lambda t: (E.body("Moon", t)[0] - E.body("Sun", t)[0]) % 360.0
    out = []
    t = jd0 - span; prev = el(t)
    while t < jd0 + span:
        t2 = t + 0.5; cur = el(t2)
        for target, kind in ((0.0, "new"), (180.0, "full")):
            g = lambda x: (el(x) - target + 180.0) % 360.0 - 180.0
            if g(t) < 0 <= g(t2) and abs(g(t)) < 90 and abs(g(t2)) < 90:
                a, b = t, t2
                for _ in range(30):
                    m = (a + b) / 2
                    if g(m) < 0: a = m
                    else: b = m
                jd = (a + b) / 2
                sun = E.body("Sun", jd)[0]; moon = E.body("Moon", jd)[0]; rahu = E.body("Rahu", jd)[0]
                nd = min(abs((sun - rahu + 180) % 360 - 180), abs((sun - rahu) % 360 - 180))
                ecl = (kind == "new" and nd < 18.0) or (kind == "full" and nd < 12.0)
                out.append({"kind": kind, "date": E.jd_to_datetime(jd).date().isoformat(), "eclipse": ecl,
                            "node_distance": round(nd, 1), "sun_star": _star(sun), "moon_star": _star(moon)})
        t, prev = t2, cur
    return out


def _who(kind, enemies, label):
    names = []
    for q in sorted(set(kind) | set(enemies)):
        tags = ([label] if q in kind else []) + (["enemy"] if q in enemies else [])
        names.append(f"{q} ({', '.join(tags)})")
    return ", ".join(names)


def transit_now(chart, day=None):
    """Transit refinements for one day, counted from the birth Moon (PD 26.1).

    Per planet: house from the Moon; good place or not (PD 26.2); which third of the sign it gives in and whether it
    is in that third now (PD 26.25, BJ 22.6, JP 2.82); dignity and combustion in transit (PD 26.31-32); aspects from
    benefics, malefics and enemies (PD 26.30); its own ashtakavarga points there (PD 26.41); the obstruction of
    engine/transits.gochara (PD 26.3-8). Star transits over the 1st, 10th and 19th stars from the birth star, and
    eclipses on them (PD 26.26-29)."""
    day = _day(day); jd = _jd(day)
    moon = chart["moon_rashi"]; av = ashtakavarga(chart)
    pos = {p: E.body(p, jd) for p in NINE}
    S = {p: int(pos[p][0] // 30) + 1 for p in NINE}
    sun = pos["Sun"][0]
    try:
        vedha = TR.gochara(moon, day)
    except Exception:                                       # noqa: BLE001
        vedha = {}
    planets = {}
    for p in NINE:
        lon, speed = pos[p][0], pos[p][1]
        sg, deg = S[p], lon % 30
        h = hfrom(sg, moon); fav = h in GOOD[p]
        third_now = ("first", "middle", "last")[min(2, int(deg // 10))]
        rule = THIRD.get(p)
        active = None if rule is None else (rule == "throughout" or rule == third_now)
        r = {"sign": sg, "sign_name": RASHI_NAMES[sg - 1], "deg": round(deg, 2), "house_from_moon": h,
             "favourable": fav, "gives_in": rule or "not stated (PD 26.25 names Rahu, not Ketu)",
             "third_now": third_now, "in_its_third": active, "modifiers": []}
        if p in SEVEN:
            dig = _dignity(p, lon)
            orb = COMBUST_ORB.get(p)
            if orb and speed < 0: orb = {"Mercury": 12, "Venus": 8}.get(p, orb)
            comb = bool(orb) and abs((lon - sun + 180) % 360 - 180) < orb
            strong = _strong_word(dig); weak = dig.startswith("Debilitated") or dig == "Enemy's sign" or comb
            asp = [q for q in SEVEN if q != p and aspects_sign(q, S[q], sg)]
            ben = [q for q in asp if q in NAT_BEN]; mal = [q for q in asp if q not in NAT_BEN]
            enemies = [q for q in asp if q in RAS["planets"][p]["enemies"]]
            r.update(dignity=dig, combust=comb, aspected_by=asp)
            if fav:
                if weak:
                    net = "fruitless"; r["modifiers"].append("PD 26.32: in a good place but " + ("combust" if comb else dig.lower()) + " - fruitless")
                elif mal or enemies:
                    net = "fruitless"; r["modifiers"].append(f"PD 26.30: good result aspected by {_who(mal, enemies, 'malefic')} - fruitless")
                elif strong:
                    net = "full"; r["modifiers"].append(f"PD 26.31: in a good place and {dig.lower()} - gives in full")
                else:
                    net = "good"
            else:
                if strong:
                    net = "no harm"; r["modifiers"].append(f"PD 26.31: in an unfavourable place but {dig.lower()} - does no harm")
                elif ben or enemies:
                    net = "fruitless (the hard result does not come)"
                    r["modifiers"].append(f"PD 26.30: hard result aspected by {_who(ben, enemies, 'benefic')} - fruitless")
                elif weak:
                    net = "much hardship"; r["modifiers"].append("PD 26.32: in an unfavourable place and " + ("combust" if comb else dig.lower()) + " - much hardship")
                else:
                    net = "unfavourable"
            ts = transit_score(av, p, sg, deg)
            r["own_points"] = ts["bav"]
            if ts["bav"] is not None and ts["bav"] >= 5 and not fav:
                r["modifiers"].append(f"PD 26.41: {ts['bav']} points in its own table here - gives good even in a hard place")
        else:
            net = "good" if fav else "unfavourable"
        v = vedha.get(p) or {}
        if fav and v.get("blocked_by"):
            r["modifiers"].append(f"PD 26.3-8: obstructed by {', '.join(v['blocked_by'])}")
            if net in ("good", "full"): net = "good but obstructed"
        r["net"] = net
        planets[p] = r
    # --- star transits (PD 26.26-29)
    n = NAK_NAMES.index(chart["janma_nakshatra"]) + 1
    sens = {n: "1st (birth star)", (n + 8) % 27 + 1: "10th", (n + 17) % 27 + 1: "19th"}
    hits, entries = [], []
    for p in NINE:
        st = _star(pos[p][0]); st0 = _star(E.body(p, jd - 1)[0])
        if st in sens:
            hits.append({"planet": p, "star": NAK_NAMES[st - 1], "which": sens[st], "malefic": p in MALEFIC,
                         "entered_today": st != st0})
    ecl = []
    for s in _syzygies(day):
        if not s["eclipse"]:
            continue
        st = s["moon_star"] if s["kind"] == "full" else s["sun_star"]
        ecl.append({**s, "star": NAK_NAMES[st - 1], "on_sensitive_star": sens.get(st)})
    return {"day": day.isoformat(), "moon_sign": RASHI_NAMES[moon - 1], "planets": planets,
            "sensitive_stars": {NAK_NAMES[k - 1]: v for k, v in sens.items()}, "star_hits": hits, "eclipses": ecl}


# ============================================================================================================
# 2. Ashtakavarga extras (BPHS 70)
# ============================================================================================================
def avoid_days(chart, day=None, days=30):
    """BPHS 70.21: on days when the Moon is in a sign with many blanks in its own table, avoid auspicious work.
    'Many blanks' = 3 points or fewer (convention ours); 5 or more = good (JP 10.9)."""
    day = _day(day); row = ashtakavarga(chart)["bav"]["Moon"]
    avoid = [i + 1 for i, x in enumerate(row) if x <= 3]
    good = [i + 1 for i, x in enumerate(row) if x >= 5]
    spans, cur = [], None
    for k in range(days):
        d = day + dt.timedelta(days=k); sg = TR.sign_on("Moon", d)
        if sg in avoid:
            if cur and cur["sign"] == sg and (d - dt.date.fromisoformat(cur["to"])).days == 1:
                cur["to"] = d.isoformat()
            else:
                cur = {"sign": sg, "sign_name": RASHI_NAMES[sg - 1], "points": row[sg - 1], "from": d.isoformat(), "to": d.isoformat()}
                spans.append(cur)
    today = TR.sign_on("Moon", day)
    return {"moon_table": dict(zip(RASHI_NAMES, row)), "avoid_signs": [RASHI_NAMES[s - 1] for s in avoid],
            "good_signs": [RASHI_NAMES[s - 1] for s in good], "today": {"sign": RASHI_NAMES[today - 1],
            "points": row[today - 1], "avoid": today in avoid}, "spans": spans, "verse": "BPHS 70.21"}


KARAKA_HOUSE = {"Mars": (3, "brothers and sisters, courage, steadiness, land", "BPHS 70.24-27"),
                "Mercury": (4, "family, maternal uncle, friends", "BPHS 70.28-29"),
                "Jupiter": (5, "knowledge, right conduct, children", "BPHS 70.30, 70.33")}


def karaka_houses(chart, day=None):
    """The 3rd from Mars, 4th from Mercury and 5th from Jupiter, each read in the planet's own table, and where that
    planet is passing now. 'Many' = 5 or more, 'few' = 3 or fewer (JP 10.3-9; the trine reduction of 70.25 is not
    coded, so raw points are used - convention ours). The count of children of 70.31-32 is not used."""
    day = _day(day); av = ashtakavarga(chart); out = {}
    for p, (n, matter, verse) in KARAKA_HOUSE.items():
        row = av["bav"][p]; ks = sign_at(chart["planets"][p]["rashi"], n)
        now = TR.sign_on(p, day)
        lvl = lambda x: "many" if x >= 5 else "few" if x <= 3 else "middling"
        out[p] = {"house": n, "matter": matter, "verse": verse, "sign": RASHI_NAMES[ks - 1], "points": row[ks - 1],
                  "level": lvl(row[ks - 1]), "transit_sign": RASHI_NAMES[now - 1], "transit_points": row[now - 1],
                  "transit_level": lvl(row[now - 1]), "passing_karaka_house": now == ks}
    return out


def kakshya_now(chart, day=None):
    """Eighth-part (kakshya) of each transiting planet: the part's lord and whether it gave a point (PD 23.16-19;
    computed by engine/ashtakavarga.transit_score)."""
    day = _day(day); jd = _jd(day); av = ashtakavarga(chart); out = {}
    for p in SEVEN:
        lon = E.body(p, jd)[0]; sg = int(lon // 30) + 1; deg = lon % 30
        ts = transit_score(av, p, sg, deg)
        out[p] = {"sign": RASHI_NAMES[sg - 1], "deg": round(deg, 2), "part": min(int(deg // 3.75), 7) + 1,
                  "kakshya_lord": ts["kakshya_lord"], "gave_point": ts["kakshya_bindu"], "points": ts["bav"]}
    return out


# ============================================================================================================
# 3. Elements and temperament (BPHS 76)
# ============================================================================================================
ELEMENT = {"Sun": "fire", "Moon": "water", "Mars": "fire", "Mercury": "earth", "Jupiter": "ether",
           "Venus": "water", "Saturn": "air"}                       # BPHS 3.20, 76.2-5
NATURE = {"fire": "hungry, restless, brave, lean, clever, eats much, sharp, fair, proud",
          "earth": "fragrant, fond of comforts, steady happiness, strong, forgiving, a lion's voice",
          "ether": "knows words and meanings, good at policy, bold, learned, open-mouthed, very tall",
          "water": "lustrous, bears burdens, sweet-spoken, a ruler, many friends, gentle, learned",
          "air": "generous, quick to anger, fair, fond of wandering, a ruler, hard to overcome, lean"}   # 76.6-10
LUSTRE = {"fire": "golden glow, bright eyes, success in all work, victory, gain",
          "earth": "pleasant fragrance, glossy nails and teeth, gain of merit, money and comfort",
          "ether": "clarity, skill in speech, pleasure in hearing good words",
          "water": "softness and health, enjoyment of tastes",
          "air": "dullness, confusion, dejection, grief"}            # 76.11-15 (one health wording left out)


def _maha_at(chart, day):
    try:
        for m in chart["dasha"]["maha"]:
            tz = m["start"].tzinfo
            t = dt.datetime(day.year, day.month, day.day, 12, tzinfo=tz)
            if m["start"] <= t < m["end"]:
                return m["lord"]
    except Exception:                                       # noqa: BLE001
        pass
    return None


def temperament(chart, day=None, sb=None):
    """The strongest planet gives the temperament; several strong ones a mixed one (76.2-5). In its own dasha a
    planet brings out the lustre of its element - when strong as stated, when weak the reverse, debilitated or in an
    enemy's sign the opposite; 'from weak planets the results come in dreams and thoughts' (76.11-17)."""
    day = _day(day); sb = sb or _sb(chart)
    if not sb:
        return None
    order = sb["order"]; P = sb["planets"]
    top = order[0]; co = [p for p in order if P[top]["ratio"] - P[p]["ratio"] <= 0.05]
    els = []
    for p in co:
        if ELEMENT[p] not in els: els.append(ELEMENT[p])
    lord = _maha_at(chart, day); lus = None
    if lord:
        if lord in ELEMENT:
            dig = chart["planets"][lord]["dignity"]; ratio = P[lord]["ratio"]
            if dig.startswith("Debilitated") or dig == "Enemy's sign":
                cond = "debilitated or in an enemy's sign - the opposite of the lustre (76.16-17)"
            elif ratio < 1.0:
                cond = "weak - the reverse; the results come 'in dreams and thoughts' (76.16-17)"
            else:
                cond = "strong - as stated (76.16)"
            lus = {"dasha_lord": lord, "element": ELEMENT[lord], "lustre": LUSTRE[ELEMENT[lord]],
                   "strength_ratio": round(ratio, 2), "dignity": dig, "condition": cond}
        else:
            lus = {"dasha_lord": lord, "element": None, "condition": "BPHS 76.2-5 gives no element for the nodes"}
    rupa_top = max(P, key=lambda p: P[p]["rupas"])
    return {"strongest": top, "co_strongest": co, "elements": els, "mixed": len(els) > 1,
            "nature": {e: NATURE[e] for e in els}, "strongest_by_rupas": rupa_top, "dasha_lustre": lus,
            "verse": "BPHS 76.2-17"}


# ============================================================================================================
# 4. Three qualities (BPHS 77)
# ============================================================================================================
GUNA = {"Jupiter": "sattva", "Sun": "sattva", "Moon": "sattva", "Mercury": "rajas", "Venus": "rajas",
        "Saturn": "tamas", "Mars": "tamas"}                         # BPHS 3.22
GUNA_RANK = {"sattva": 3, "rajas": 2, "tamas": 1, "mixed": 0}      # 77.4: best, middle, low, neutral
GUNA_TEXT = {"sattva": "calm, self-control, austerity, purity, forgiveness, straightness, no greed, truthfulness",
             "rajas": "valour, vigour, steadiness, skill, not fleeing in battle, protection of the good",
             "tamas": "greed, untruth, dullness, laziness, skill in serving",
             "mixed": "skill in farming, trade and herding; speaks both truth and untruth"}   # 77.5-8


def _majority(planets):
    cnt = {}
    for p in planets:
        if p in GUNA: cnt[GUNA[p]] = cnt.get(GUNA[p], 0) + 1
    if not cnt:
        return None
    hi = max(cnt.values()); tops = [g for g, c in cnt.items() if c == hi]
    return tops[0] if len(tops) == 1 else "mixed"            # 77.10: dominant only when it exceeds the others


def gunas(chart, sb=None):
    """BPHS 77.1-4: born when a sattva / rajas / tamas planet is rising [or strongest]. The notes leave 'rising or
    strongest' open; both readings are returned. 'Rising' = the planets in the lagna sign (convention ours)."""
    sb = sb or _sb(chart)
    lag = chart["lagna"]["rashi"]
    rising = [p for p in SEVEN if chart["planets"][p]["rashi"] == lag]
    by_rising = _majority(rising)
    by_strongest = GUNA[sb["order"][0]] if sb else None
    main = by_rising or by_strongest
    return {"by_rising": by_rising, "rising_planets": rising, "by_strongest": by_strongest,
            "strongest": sb["order"][0] if sb else None, "quality": main,
            "agree": by_rising is None or by_strongest is None or by_rising == by_strongest,
            "marks": GUNA_TEXT.get(main), "ambiguity": "BPHS 77.1-4 'rising or strongest' - both readings shown",
            "verse": "BPHS 77.1-10"}


def gunas_match(chart_a, chart_b):
    """BPHS 77.11-13: 'between bride and groom affection is steady only when they are alike in qualities'; a pairing
    of unequal types works when the one relied upon is the higher. Compared on both readings of 77.1-4."""
    a, b = gunas(chart_a), gunas(chart_b)
    res = {}
    for key in ("by_rising", "by_strongest"):
        x, y = a[key], b[key]
        if x is None or y is None:
            res[key] = {"a": x, "b": y, "alike": None}
            continue
        hi = "a" if GUNA_RANK[x] > GUNA_RANK[y] else "b" if GUNA_RANK[y] > GUNA_RANK[x] else None
        res[key] = {"a": x, "b": y, "alike": x == y, "higher": hi}
    alike = [r["alike"] for r in res.values() if r["alike"] is not None]
    steady = all(alike) if alike else None
    note = ("alike in quality on every available reading - 'affection is steady' (77.11-13)" if steady
            else "unlike in quality - per 77.11-13 the pairing works when the one relied upon is the higher"
            if steady is False else "not enough data")
    return {"a": a, "b": b, "compare": res, "steady": steady, "note": note,
            "ambiguity": "77.1-4 'rising or strongest' - both compared", "verse": "BPHS 77.11-13"}


# ============================================================================================================
# 5. Graded divisional dignities
# ============================================================================================================
TEN = (1, 3, 9, 10, 2, 30, 7, 60, 16, 12)                          # PD 3.1-2, the ten divisions
GRADE = {2: "Parijata", 3: "Uttama", 4: "Gopura", 5: "Simhasana", 6: "Paravata", 7: "Devaloka", 8: "Brahmaloka",
         9: "Airavata", 10: "Shridhama"}                           # BPHS 6.42-51 (ten-division scheme)
OTHER_LISTS = "JP 1.44-46 gives the same names but none for eight; PD 3.7-10 calls the eighth Suraloka"


def _good_div(p, sign):
    d = RAS["planets"][p]
    return sign in d["own"] or sign == d["exalt"]["rashi"]


def graded_dignities(chart):
    """Count, for each planet, the divisions of the ten-division scheme (PD 3.1-2) in which it is in its own or
    exaltation sign (BPHS 6.52), and give the grade name of BPHS 6.42-51 with the result the texts attach."""
    v = View(chart); lag = chart["lagna"]["rashi"]
    lords = {h: v.lord(h) for h in range(1, 13)}
    out = {}
    for p in SEVEN:
        d = chart["planets"][p]; good = []
        for n in TEN:
            sg = d["rashi"] if n == 1 else d.get(f"D{n}") or varga_rashi(d["lon"], n)
            if _good_div(p, sg): good.append(f"D{n}")
        k = len(good); name = GRADE.get(k)
        res = []
        if name:
            res.append("results rising with the number of good divisions (PD 3.7-10; JP 7.110)")
            owns = [h for h, L in lords.items() if L == p]
            if 1 in owns:
                res.append("as lagna lord: rising grades of happiness, health, wealth and rule (BPHS 36.38-39)")
            if any(h in (1, 4, 7, 10, 5, 9) for h in owns):
                res.append("as lord of a kendra, the 5th or the 9th: generosity and rank, learning, up to pilgrimage, "
                           "sacrifice and renunciation by grade (BPHS 41.18-27); the grade of a raja yoga it joins (41.29-34)")
            if 2 in owns and k >= 6 and any(q in BENEFIC for q in v.conj(p)):
                res.append("as 2nd lord with a benefic in Paravata or higher: all wealth comes without effort (BPHS 11.11)")
        out[p] = {"good_divisions": good, "count": k, "grade": name, "results": res}
    return {"planets": out, "divisions": [f"D{n}" for n in TEN], "names": GRADE, "other_lists": OTHER_LISTS,
            "verse": "BPHS 6.42-51; PD 3.1-2, 3.7-10; JP 1.44-46"}


# ============================================================================================================
# 6. Vimshopaka - the second measure (distance from the Sun) and the combined grade
# ============================================================================================================
def _band(x):
    return "none" if x < 5 else "small" if x < 10 else "middling" if x < 15 else "full"   # BPHS 7.26-27


def vimshopaka_combined(chart):
    """First measure from engine/classical.vimshopaka (7.17-27). Second measure: full when opposite the Sun, nil when
    with it, proportional between (7.28-32), put on the same 0-20 scale. Both full = 'very full', both weak = 'very
    weak' (7.28-32); otherwise the two grades side by side. The Sun has no second measure."""
    first = vimshopaka(chart); sun = chart["planets"]["Sun"]["lon"]; out = {}
    for p in SEVEN:
        f = first[p]
        if p == "Sun":
            out[p] = {"first": f["points"], "first_grade": f["grade"], "second": None, "second_grade": None,
                      "combined": f["grade"] + " (no second measure for the Sun)"}
            continue
        el = abs((chart["planets"][p]["lon"] - sun + 180) % 360 - 180)
        s = round(20.0 * el / 180.0, 1); g2 = _band(s); g1 = f["grade"]
        weak = {"none", "small"}
        comb = ("very full" if g1 == g2 == "full" else "very weak" if g1 in weak and g2 in weak
                else f"{g1} / {g2}")
        out[p] = {"first": f["points"], "first_grade": g1, "elongation": round(el, 1), "second": s,
                  "second_grade": g2, "combined": comb}
    return {"planets": out, "verse": "BPHS 7.17-32"}


# ============================================================================================================
# 7. Against the father's chart (BPHS 70.15-18; JP 13.52-57) - non-bereavement parts only
# ============================================================================================================
def with_father(child_chart, father_chart):
    """BPHS 70.15-18: the child born with the 3rd sign from the father's birth sign rising lives on the father's
    wealth; with the 10th from it - has the father's qualities; 'its lord in the lagna' - excels the father.
    'Birth sign' is read as the father's Moon sign, and his lagna is shown as the other reading; 'its lord' is read
    both as the lord of that 10th sign and as the lord of the father's birth sign (ambiguities marked).
    JP 13.52-57: the child's lagna in the father's 10th sign - takes after him; the child's star 3rd from the
    father's - obedient; 6th or 8th - at odds. The timing verses 70.5-14 are not used."""
    cl = child_chart["lagna"]["rashi"]
    in_lagna = {p for p in SEVEN if child_chart["planets"][p]["rashi"] == cl}
    refs = {"father_moon_sign": father_chart["moon_rashi"], "father_lagna": father_chart["lagna"]["rashi"]}
    out = {"child_lagna": RASHI_NAMES[cl - 1], "readings": {}}
    for k, ref in refs.items():
        third, tenth = sign_at(ref, 3), sign_at(ref, 10)
        L10, Lref = RASHI_LORD[tenth - 1], RASHI_LORD[ref - 1]
        r = {"ref_sign": RASHI_NAMES[ref - 1], "third": RASHI_NAMES[third - 1], "tenth": RASHI_NAMES[tenth - 1],
             "lives_on_fathers_wealth": cl == third, "has_fathers_qualities": cl == tenth,
             "excels_father_lord_of_10th_in_lagna": L10 in in_lagna, "excels_father_lord_of_birth_sign_in_lagna": Lref in in_lagna}
        out["readings"][k] = r
    fs = NAK_NAMES.index(father_chart["janma_nakshatra"]) + 1; cs = NAK_NAMES.index(child_chart["janma_nakshatra"]) + 1
    cnt = (cs - fs) % 27 + 1; c9 = (cnt - 1) % 9 + 1
    out["star_count_from_father"] = cnt
    out["jp_13"] = {"takes_after_father": cl == sign_at(father_chart["lagna"]["rashi"], 10),
                    "obedient_3rd_star": c9 == 3, "at_odds_6th_or_8th_star": c9 in (6, 8),
                    "note": "star count taken in the nine-star cycle (convention ours); JP 13.52-57"}
    hits = []
    for k, r in out["readings"].items():
        ref = "father's Moon sign" if k == "father_moon_sign" else "father's lagna"
        if r["lives_on_fathers_wealth"]: hits.append(f"lagna is the 3rd from the {ref}: lives on the father's wealth (BPHS 70.15-18)")
        if r["has_fathers_qualities"]: hits.append(f"lagna is the 10th from the {ref}: has the father's qualities (BPHS 70.15-18)")
        if r["excels_father_lord_of_10th_in_lagna"] or r["excels_father_lord_of_birth_sign_in_lagna"]:
            hits.append(f"the lord named in 70.15-18 (counted from the {ref}) is in the lagna: excels the father")
    if out["jp_13"]["takes_after_father"]: hits.append("lagna is the father's 10th sign: takes after him (JP 13.52-57)")
    if out["jp_13"]["obedient_3rd_star"]: hits.append("star 3rd from the father's: obedient (JP 13.52-57)")
    if out["jp_13"]["at_odds_6th_or_8th_star"]: hits.append("star 6th or 8th from the father's: at odds (JP 13.52-57)")
    out["statements"] = hits
    out["ambiguity"] = "'birth sign' (Moon sign or lagna) and 'its lord' (of the 10th or of the birth sign) - all shown"
    out["verse"] = "BPHS 70.15-18; JP 13.52-57"
    return out


# ============================================================================================================
# 8. Descriptive lookups
# ============================================================================================================
DIGNITY_TEXT = {   # PD 9.14-19
    "exalted": "owner of treasures, praised by rulers, a home of great wealth, noble qualities",
    "own": "an established and steady position through a patron, new land and house in its period, regard from people, recovery of what was lost",
    "friend": "success of work through friends, new friendships, good spouse, children, money and fortune, everyone's goodwill",
    "enemy": "a lowered state, living on others and in another's house, want, trouble from rivals - 'even a friend turns hostile'",
    "debilitated": "a fall in one's work, dejection, debt, low company, living in a poor place, service, pointless travel and effort",
    "neutral": "no special result",
    "combust": "[loss], pointless quarrel, blame, humiliation"}
PAIR_TEXT = {      # PD 18.1-5 (= BJ 14), bracketed wordings removed by _scrub
    ("Sun", "Moon"): "a maker of machines or stone-work", ("Sun", "Mars"): "[given to wrong]",
    ("Sun", "Mercury"): "skilled, intelligent, famous and happy", ("Sun", "Jupiter"): "harsh, busy with others' work",
    ("Sun", "Venus"): "earns by the stage or by arms", ("Sun", "Saturn"): "skilled with metals or vessels",
    ("Moon", "Mars"): "[deals in liquor and pots], hard on the mother",
    ("Moon", "Mercury"): "courteous speech, clever with money, fortune and fame",
    ("Moon", "Jupiter"): "valiant, first in the family, an unsteady mind, lord of wealth",
    ("Moon", "Venus"): "skilled in the cloth trade", ("Moon", "Saturn"): "[a birth wording]",
    ("Mars", "Mercury"): "a trader in roots and oils, a wrestler",
    ("Mars", "Jupiter"): "head of a town, a ruler, or a learned man with wealth",
    ("Mars", "Venus"): "a herdsman, wrestler, skilled, a gambler", ("Mars", "Saturn"): "unhappy, untruthful, censured",
    ("Mercury", "Jupiter"): "a performer, fond of song and dance", ("Mercury", "Venus"): "eloquent, lord of land and of a group",
    ("Mercury", "Saturn"): "clever at deception", ("Jupiter", "Venus"): "good learning, wealth, spouse, many qualities",
    ("Jupiter", "Saturn"): "a barber, potter or cook",
    ("Venus", "Saturn"): "weak sight, wealth that grows through a woman, knows writing, books and painting"}
STAR_TEXT = {      # BJ 16 (bracketed labels are not passed on)
    "Ashwini": "fond of ornaments, good-looking, well liked, skilful, intelligent",
    "Bharani": "resolute, truthful, healthy, skilful, happy", "Krittika": "big eater, fond of others' partners, vigorous, well known",
    "Rohini": "truthful, clean, pleasant in speech, steady-minded, good-looking",
    "Mrigashira": "restless, clever, timid, able, energetic, wealthy, enjoys life", "Ardra": "[crafty, proud, ungrateful, harsh]",
    "Punarvasu": "self-controlled, happy, good-natured, slow, sickly, thirsty, content with little",
    "Pushya": "calm, well liked, learned, wealthy, attached to duty", "Ashlesha": "[crafty, eats anything, ungrateful, a cheat]",
    "Magha": "many servants and money, enjoys life, devoted to gods and ancestors, very enterprising",
    "Purva Phalguni": "pleasant speech, generous, bright, a traveller, serves those in authority",
    "Uttara Phalguni": "well liked, earns by learning, enjoys life, happy", "Hasta": "energetic, bold, [drinks, hard, thievish]",
    "Chitra": "wears varied clothes and garlands, fine eyes and limbs",
    "Swati": "self-controlled, a trader, kind, pleasant speech, dutiful",
    "Vishakha": "[envious, greedy], bright, a clever speaker, quarrelsome",
    "Anuradha": "wealthy, lives abroad, cannot bear hunger, a traveller", "Jyeshtha": "few friends, contented, dutiful, quick to anger",
    "Mula": "proud, wealthy, happy, not harsh, steady, enjoys life", "Purva Ashadha": "a pleasing spouse, proud, a firm friend",
    "Uttara Ashadha": "modest, dutiful, many friends, grateful, well liked",
    "Shravana": "prosperous, learned, a generous spouse, wealthy, well known",
    "Dhanishta": "generous, rich, brave, fond of music, eager for money",
    "Shatabhisha": "plain-spoken, [given to a vice], overcomes rivals, daring, hard to win over",
    "Purva Bhadrapada": "anxious, led by the spouse, wealthy, able, tight with money",
    "Uttara Bhadrapada": "a speaker, happy, has children, overcomes rivals, dutiful", "Revati": "well-formed, well liked, brave, clean, wealthy"}
PD8_VERSES = {"Sun": "8.1-4", "Moon": "8.5-7", "Mars": "8.8-10", "Mercury": "8.11-13", "Jupiter": "8.14-16",
              "Venus": "8.17-19", "Saturn": "8.20-24", "Rahu": "8.25-27", "Ketu": "8.28-33"}
JP8_HOUSE_NOTE = "JP 8.56-101 (each planet in each house; pointer only - the note summarises, it does not list)"
ORD = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "6th": 6, "7th": 7, "8th": 8, "9th": 9, "10th": 10,
       "11th": 11, "12th": 12}


def _pd8_table():
    """Read the planet-in-house cells of PD ch. 8 from kb/sources/phaladeepika/ch08-16.md. {} if unreadable."""
    out = {}
    try:
        txt = open(os.path.join(KB, "phaladeepika", "ch08-16.md"), encoding="utf-8").read()
    except OSError:
        return out
    for line in txt.splitlines():
        m = re.match(r"^\|\s*(\d{1,2})\s*\|(.*)\|\s*$", line)
        if m:
            cells = [c.strip() for c in m.group(2).split("|")]
            if len(cells) == 7:
                for p, c in zip(SEVEN, cells):
                    hard = c.startswith("-")
                    c = c.lstrip("- ").strip()
                    out[(p, int(m.group(1)))] = ("(mainly hardship) " if hard else "") + c
        for node, tag in (("Rahu", "v.25-27 Rahu:"), ("Ketu", "v.28-33 Ketu:")):
            if tag in line:
                body = line.split(tag, 1)[1].replace("**", "")
                for seg in body.split(";"):
                    mm = re.match(r"\s*(\d{1,2}(?:st|nd|rd|th))\s+(.*)", seg)
                    if mm and mm.group(1) in ORD:
                        out[(node, ORD[mm.group(1)])] = mm.group(2).strip().rstrip(".")
    return out


def _dig_key(dig):
    if dig.startswith("Exalted"): return "exalted"
    if dig.startswith("Debilitated"): return "debilitated"
    if dig in ("Own sign", "Moolatrikona"): return "own"
    if dig == "Friend's sign": return "friend"
    if dig == "Enemy's sign": return "enemy"
    return "neutral"


def lookups(chart):
    """Pointers into the kb notes for each planet in its sign and house, for conjunctions, and for aspects on the
    Moon; the short description is copied (and scrubbed) where the note gives one, else only the pointer."""
    v = View(chart); pd8 = _pd8_table(); out = {"planets": {}, "conjunctions": [], "moon_aspects": {}}
    for p in PLANET_ORDER:
        d = chart["planets"][p]; sg = RASHI_NAMES[d["rashi"] - 1]; h = d["bhava"]
        ptrs = []
        if p == "Moon":
            ptrs.append({"source": "BJ 17", "text": None, "pointer": f"Moon in {sg} (BJ 17; 17.13: full when sign, lord and Moon are strong)"})
        elif p in SEVEN:
            ptrs.append({"source": "BJ 18", "text": None, "pointer": f"{p} in {sg} (BJ 18)"})
        ptrs.append({"source": "JP 8.39-45", "text": None, "pointer": f"{p} in {sg} (JP 8.39-45; v.45: the navamsa likewise)"})
        if p in SEVEN:
            k = _dig_key(d["dignity"])
            ptrs.append({"source": "PD 9.14-19", "text": _scrub(DIGNITY_TEXT[k]), "pointer": f"{p}: {d['dignity']} (PD 9.14-19)"})
            if d.get("combust"):
                ptrs.append({"source": "PD 9.19", "text": _scrub(DIGNITY_TEXT["combust"]), "pointer": f"{p} combust (PD 9.14-19)"})
            if d.get("retrograde"):
                ptrs.append({"source": "PD 9.20", "text": "gives the result of exaltation even in an enemy's or debilitation sign",
                             "pointer": f"{p} retrograde (PD 9.20)"})
            if d["D9"] == d["rashi"]:
                ptrs.append({"source": "PD 9.20", "text": "gives as if in its own sign", "pointer": f"{p} vargottama (PD 9.20)"})
            ptrs.append({"source": "JP 8.104-114", "text": None, "pointer": f"{p} by dignity (JP 8.104-114)"})
        cell = pd8.get((p, h))
        ptrs.append({"source": f"PD {PD8_VERSES[p]}", "text": _scrub(cell) if cell else None,
                     "pointer": f"{p} in house {h} (PD {PD8_VERSES[p]})"})
        if p in SEVEN:
            ptrs.append({"source": "BJ 20", "text": None, "pointer": f"{p} in house {h} (BJ 20.1-9; weigh by dignity, 20.10-11)"})
        ptrs.append({"source": "JP 8", "text": None, "pointer": f"{p} in house {h} - {JP8_HOUSE_NOTE}"})
        ptrs.append({"source": "Chamatkara Chintamani", "text": None,
                     "pointer": f"{p} in house {h} (Chamatkara Chintamani, one verse per planet per house; nature only)"})
        ptrs.append({"source": "Bhrigu Sutram", "text": None,
                     "pointer": f"{p} in house {h} (Bhrigu Sutram; its fixed ages are not adopted)"})
        out["planets"][p] = {"sign": sg, "house": h, "lookups": ptrs}
    # lagna sign
    lag = chart["lagna"]["rashi"]
    out["lagna"] = {"sign": RASHI_NAMES[lag - 1], "pointer": f"lagna in {RASHI_NAMES[lag - 1]} (PD 9.{lag}; BJ 18.20: "
                    "the Moon's sign results apply to the lagna as well)"}
    # birth star
    st = chart["janma_nakshatra"]
    out["birth_star"] = {"star": st, "text": _scrub(STAR_TEXT.get(st, "")) or None, "pointer": f"{st} (BJ 16)"}
    # conjunctions
    seen = set()
    for sg in range(1, 13):
        grp = [p for p in SEVEN if chart["planets"][p]["rashi"] == sg]
        if len(grp) < 2 or sg in seen:
            continue
        seen.add(sg)
        for i, a in enumerate(grp):
            for b in grp[i + 1:]:
                key = (a, b) if (a, b) in PAIR_TEXT else (b, a)
                out["conjunctions"].append({"planets": [a, b], "sign": RASHI_NAMES[sg - 1],
                                            "text": _scrub(PAIR_TEXT.get(key, "")) or None,
                                            "pointer": f"{a} with {b} (PD 18.1-5 = BJ 14; JP 8.1-38)"})
        if len(grp) >= 3:
            out["conjunctions"].append({"planets": grp, "sign": RASHI_NAMES[sg - 1], "text": None,
                                        "pointer": f"{len(grp)} planets together (JP 8.1-38)"})
    # aspects on the Moon
    ms = chart["planets"]["Moon"]["rashi"]; mn = chart["planets"]["Moon"]["D9"]
    for q in SEVEN:
        if q != "Moon" and aspects_sign(q, chart["planets"][q]["rashi"], ms):
            out["moon_aspects"][q] = {"pointer": f"Moon in {RASHI_NAMES[ms - 1]} aspected by {q} (BJ 19; PD 18.6-11; "
                                                 f"JP 8.48-54); in the navamsa of {RASHI_LORD[mn - 1]} (PD 18.12-15; BJ 19.9: "
                                                 "a strong navamsa lord overrides)", "text": None}
    return out


# ============================================================================================================
# 9. Already computed, not printed before: bhava bala, houses from the Sun, D40/D45, argala refinements
# ============================================================================================================
def exposed(chart, sb=None):
    sb = sb or _sb(chart); out = {}
    if sb:
        i = chart["input"]; off = i["local"].utcoffset().total_seconds() / 3600.0
        bb = bhava_bala(i["date"], i["time"][:5], i["lat"], i["lon"], off, _sb=sb)
        out["bhava_bala"] = {h: {"rupas": round(d["rupas"], 2), "rank": d["rank"], "lord": d["lord"]} for h, d in bb["houses"].items()}
    else:
        out["bhava_bala"] = None
    v = View(chart); hs = house_table(v, v.s["Sun"])
    out["houses_from_sun"] = {h: {"sign": d["sign"], "lord": d["lord"], "occupants": d["occupants"]} for h, d in hs.items()}
    out["d40_d45"] = {p: {"D40": RASHI_NAMES[chart["planets"][p]["D40"] - 1], "D45": RASHI_NAMES[chart["planets"][p]["D45"] - 1]}
                      for p in PLANET_ORDER}
    vg = chart["lagna"].get("vargas", {})
    if "D40" in vg:
        out["d40_d45"]["Lagna"] = {"D40": RASHI_NAMES[vg["D40"] - 1], "D45": RASHI_NAMES[vg["D45"] - 1]}
    out["uses"] = "D40 'good and bad', D45 'everything' (BPHS 7.1-8); houses from the Sun for the 9th, 10th, 11th (BPHS 7.39-42)"
    return out


PAIRS = ((2, 12), (4, 10), (11, 3), (5, 9))


def argala_on(chart, target, strength):
    """Argala on one sign with the refinements of BPHS 31.4 (weaker or fewer obstructors do not count) and 31.6
    (for Rahu and Ketu the count is reversed - reading ours)."""
    S = {p: chart["planets"][p]["rashi"] for p in NINE}
    def place(p):
        return (target - S[p]) % 12 + 1 if p in ("Rahu", "Ketu") else hfrom(S[p], target)
    formed, blocked = [], []
    for a, o in PAIRS:
        A = [p for p in NINE if place(p) == a]; O = [p for p in NINE if place(p) == o]
        if not A:
            continue
        sa, so = sum(strength[p] for p in A), sum(strength[p] for p in O)
        is_blocked = bool(O) and len(O) >= len(A) and so >= sa
        (blocked if is_blocked else formed).append({"from": a, "planets": A, "obstructed_by": O,
                                                    "strength": round(sa, 2), "obstruction_strength": round(so, 2)})
    m3 = [p for p in NINE if p in MALEFIC and place(p) == 3]
    if len(m3) >= 3:
        formed.append({"from": 3, "planets": m3, "obstructed_by": [], "reverse": True})
    pl = [p for x in formed for p in x["planets"]]
    return {"formed": formed, "blocked": blocked, "planets": pl,
            "grade": None if not pl else "weak" if len(pl) == 1 else "middling" if len(pl) == 2 else "best"}


def argala_refined(chart, sb=None):
    sb = sb or _sb(chart)
    rup = {p: (sb["planets"][p]["rupas"] if sb else 1.0) for p in SEVEN}
    for n in ("Rahu", "Ketu"):
        rup[n] = rup[RASHI_LORD[chart["planets"][n]["rashi"] - 1]]
    base = _argala(chart); lag = chart["lagna"]["rashi"]; out = {"houses": {}, "planets": {}, "points": {}}
    for h in range(1, 13):
        r = argala_on(chart, sign_at(lag, h), rup)
        b = base[h]
        changed = sorted(set(r["planets"]) ^ set(b["planets"]))
        out["houses"][h] = {**r, "base_planets": b["planets"], "changed": changed}
    for p in NINE:
        out["planets"][p] = argala_on(chart, chart["planets"][p]["rashi"], rup)      # 31.8: argala on a planet
    v = View(chart); al = arudhas(v)["AL"]; al_sign = RASHI_NAMES.index(al["sign"]) + 1
    pts = {"lagna": lag, "7th": sign_at(lag, 7), "AL (arudha lagna)": al_sign, "7th from AL": sign_at(al_sign, 7)}
    for k, sg in pts.items():
        r = argala_on(chart, sg, rup)
        r["sign"] = RASHI_NAMES[sg - 1]
        r["unobstructed_31_11"] = bool(r["formed"]) and not r["blocked"]
        out["points"][k] = r
    out["famous_31_11"] = any(out["points"][k]["unobstructed_31_11"] for k in ("lagna", "7th", "AL (arudha lagna)"))
    out["verse"] = "BPHS 31.4, 31.6, 31.8, 31.11"
    return out


# ============================================================================================================
# Interface
# ============================================================================================================
def analyse(chart, day=None) -> dict:
    day = _day(day); sb = _sb(chart)
    return {"day": day.isoformat(),
            "transit": transit_now(chart, day),
            "avoid_days": avoid_days(chart, day),
            "karaka_houses": karaka_houses(chart, day),
            "kakshya": kakshya_now(chart, day),
            "temperament": temperament(chart, day, sb),
            "gunas": gunas(chart, sb),
            "graded_dignities": graded_dignities(chart),
            "vimshopaka": vimshopaka_combined(chart),
            "lookups": lookups(chart),
            "exposed": exposed(chart, sb),
            "argala": argala_refined(chart, sb),
            "excluded": EXCLUDED, "conventions": CONVENTIONS}


def _f(id_, part, text, data=None):
    return {"id": id_, "part": part, "weight": "note", "text": text, "rule": "chart_extras", "data": data or {}}


def findings(chart, day=None) -> list:
    a = analyse(chart, day); out = []
    for p, g in a["graded_dignities"]["planets"].items():
        if g["grade"]:
            out.append(_f(f"CE.grade.{p}", 2, f"{p} is in its own or exaltation sign in {g['count']} of the ten divisions "
                          f"({', '.join(g['good_divisions'])}): {g['grade']} (BPHS 6.42-51; PD 3.7-10)." +
                          (" " + "; ".join(g["results"])[:1].upper() + "; ".join(g["results"])[1:] + "." if g["results"] else ""), g))
    for p, x in a["vimshopaka"]["planets"].items():
        if x["combined"] in ("very full", "very weak"):
            out.append(_f(f"CE.vimshopaka.{p}", 2, f"{p}: twenty-point strength {x['first']} and distance-from-Sun measure "
                          f"{x['second']} - '{x['combined']}' for as long as its dasha lasts (BPHS 7.28-32).", x))
    t = a["temperament"]
    if t:
        out.append(_f("CE.element", 3, f"Strongest planet {t['strongest']}: element {' and '.join(t['elements'])} - "
                      + "; ".join(f"{e}: {t['nature'][e]}" for e in t["elements"]) + " (BPHS 76.2-10)."))
        lu = t["dasha_lustre"]
        if lu and lu.get("element"):
            out.append(_f("CE.lustre", 5, f"Running dasha of {lu['dasha_lord']} brings out the 'lustre' of {lu['element']}: "
                          f"{lu['lustre']} - {lu['condition']} (BPHS 76.11-17).", lu))
    g = a["gunas"]
    if g["quality"]:
        out.append(_f("CE.guna", 3, f"Quality {g['quality']} (by rising: {g['by_rising'] or 'no planet rising'}; by strongest "
                      f"{g['strongest']}: {g['by_strongest']}): {g['marks']} (BPHS 77.1-10; 'rising or strongest' is "
                      "ambiguous in the text)."))
        out.append(_f("CE.guna_match", 10, f"For matching, BPHS 77.11-13: affection between bride and groom is steady only "
                      f"when they are alike in qualities - this chart is {g['quality']}; compare with the partner's "
                      "(engine.chart_extras.gunas_match)."))
    tr = a["transit"]
    for p, r in tr["planets"].items():
        if r["modifiers"]:
            out.append(_f(f"CE.transit.{p}", 5, f"{p} in transit in house {r['house_from_moon']} from the Moon "
                          f"({'good' if r['favourable'] else 'not a good'} place, PD 26.2): {r['net']} - "
                          + "; ".join(r["modifiers"]) + ".", r))
    for h in tr["star_hits"]:
        out.append(_f(f"CE.star.{h['planet']}", 5, f"{h['planet']} is on the {h['which']} star ({h['star']}) counted from "
                      f"the birth star" + (" - a malefic there is unfavourable" if h["malefic"] else "") + " (PD 26.26-29).", h))
    for e in tr["eclipses"]:
        if e["on_sensitive_star"]:
            out.append(_f("CE.eclipse", 5, f"An eclipse ({e['kind']} moon, {e['date']}) falls on {e['star']}, the "
                          f"{e['on_sensitive_star']} star from the birth star (PD 26.26-29; approximate test).", e))
    ad = a["avoid_days"]
    if ad["spans"]:
        out.append(_f("CE.avoid_days", 5, "Days to avoid for auspicious beginnings in the next 30 days (Moon in a sign with "
                      "3 points or fewer in its own table, BPHS 70.21): "
                      + ", ".join(f"{s['from']} to {s['to']} ({s['sign_name']}, {s['points']})" for s in ad["spans"]) + ".", ad))
    for p, k in a["karaka_houses"].items():
        out.append(_f(f"CE.karaka.{p}", 5, f"{ {3: '3rd', 4: '4th', 5: '5th'}[k['house']]} from {p} ({k['sign']}; {k['matter']}) has {k['points']} points in "
                      f"{p}'s own table ({k['level']}); {p} now passes {k['transit_sign']} with {k['transit_points']} "
                      f"({k['transit_level']}) ({k['verse']}).", k))
    ar = a["argala"]
    if ar["famous_31_11"]:
        out.append(_f("CE.argala_31_11", 2, "Unobstructed argala on the lagna, the 7th or the arudha lagna: 'very famous "
                      "and fortunate' (BPHS 31.11).", {k: v["planets"] for k, v in ar["points"].items()}))
    st = a["lookups"]["birth_star"]
    if st["text"]:
        out.append(_f("CE.star_nature", 3, f"Birth star {st['star']}: {st['text']} (BJ 16).", st))
    return out


def _yn(x):
    return "yes" if x else "no" if x is not None else "-"


def markdown(chart, day=None) -> str:
    a = analyse(chart, day); L = [HEADER]
    tr = a["transit"]
    L += [f"### 24.1 Transits on {tr['day']} from the birth Moon ({tr['moon_sign']}) - PD 26.2, 26.25, 26.30-32, 26.41; BJ 22.6; JP 2.82", "",
          "| Planet | Sign, deg | House from Moon | Good place (26.2) | Gives in (26.25) | In that third now | Own points | Result | Why |",
          "|---|---|---|---|---|---|---|---|---|"]
    for p, r in tr["planets"].items():
        L.append(f"| {p} | {r['sign_name']} {r['deg']:.1f} | {r['house_from_moon']} | {_yn(r['favourable'])} | {r['gives_in']} | "
                 f"{_yn(r['in_its_third'])} | {r.get('own_points', '-') if r.get('own_points') is not None else '-'} | {r['net']} | {'; '.join(r['modifiers']) or '-'} |")
    L += ["", "Sensitive stars (1st, 10th, 19th from the birth star, PD 26.26-29): "
          + ", ".join(f"{k} ({v})" for k, v in tr["sensitive_stars"].items()) + "."]
    L.append("Planets on them now: " + (", ".join(f"{h['planet']} on {h['star']} ({h['which']})" + (" - malefic, unfavourable" if h["malefic"] else "")
                                               for h in tr["star_hits"]) or "none") + ".")
    L.append("Eclipses within 15 days: " + (", ".join(f"{e['kind']} moon {e['date']} on {e['star']}" + (f" - the {e['on_sensitive_star']} star" if e["on_sensitive_star"] else "")
                                                   for e in tr["eclipses"]) or "none (approximate test)") + ".")
    ad = a["avoid_days"]
    L += ["", "### 24.2 Ashtakavarga extras - BPHS 70.21, 70.24-30, 70.33; PD 23.16-19", "",
          f"Moon's own table: avoid signs {', '.join(ad['avoid_signs']) or 'none'}; good signs {', '.join(ad['good_signs']) or 'none'}. "
          f"Today the Moon is in {ad['today']['sign']} ({ad['today']['points']} points){' - avoid' if ad['today']['avoid'] else ''}.",
          "Spans to avoid in the next 30 days: " + ("; ".join(f"{s['from']} to {s['to']} ({s['sign_name']})" for s in ad["spans"]) or "none") + ".", "",
          "| Karaka | House from it | Sign | Points | Now passing | Points there | Passing it now |", "|---|---|---|---|---|---|---|"]
    for p, k in a["karaka_houses"].items():
        L.append(f"| {p} ({k['matter']}; {k['verse']}) | {k['house']} | {k['sign']} | {k['points']} ({k['level']}) | {k['transit_sign']} | "
                 f"{k['transit_points']} ({k['transit_level']}) | {_yn(k['passing_karaka_house'])} |")
    L += ["", "| Planet | Sign, deg | Eighth-part | Its lord | Gave a point |", "|---|---|---|---|---|"]
    for p, k in a["kakshya"].items():
        L.append(f"| {p} | {k['sign']} {k['deg']:.1f} | {k['part']} | {k['kakshya_lord']} | {_yn(k['gave_point'])} |")
    t = a["temperament"]; g = a["gunas"]
    L += ["", "### 24.3 Element, temperament and the three qualities - BPHS 76.2-17, 77.1-13", ""]
    if t:
        L.append(f"Strongest planet {t['strongest']} (co-strongest: {', '.join(t['co_strongest'])}; strongest by rupas {t['strongest_by_rupas']}): "
                 f"element {' and '.join(t['elements'])}{' - mixed temperament (76.5)' if t['mixed'] else ''}.")
        for e in t["elements"]:
            L.append(f"- {e}: {t['nature'][e]} (76.6-10)")
        lu = t["dasha_lustre"]
        if lu:
            L.append(f"Running dasha: {lu['dasha_lord']} - " + (f"lustre of {lu['element']}: {lu['lustre']}; {lu['condition']}." if lu.get("element") else lu["condition"] + "."))
    L.append(f"Quality: by rising {g['by_rising'] or '-'} ({', '.join(g['rising_planets']) or 'no planet in the lagna'}); by strongest "
             f"{g['by_strongest'] or '-'} ({g['strongest'] or '-'}). Marks of {g['quality']}: {g['marks']}. Ambiguity: {g['ambiguity']}.")
    L.append("Matching (77.11-13): affection is steady only when alike in qualities - use gunas_match(chart_a, chart_b).")
    L += ["", "### 24.4 Graded divisional dignities - BPHS 6.42-51, 11.11, 36.38-39, 41.18-34; PD 3.1-2, 3.7-10; JP 1.44-46, 7.110", "",
          "| Planet | Good divisions (of " + ", ".join(a["graded_dignities"]["divisions"]) + ") | Count | Grade | Stated result |", "|---|---|---|---|---|"]
    for p, x in a["graded_dignities"]["planets"].items():
        L.append(f"| {p} | {', '.join(x['good_divisions']) or '-'} | {x['count']} | {x['grade'] or '-'} | {'; '.join(x['results']) or '-'} |")
    L.append(f"Note: {a['graded_dignities']['other_lists']}.")
    L += ["", "### 24.5 Vimshopaka, both measures - BPHS 7.17-32", "",
          "| Planet | First (20-point) | Grade | Distance from Sun | Second | Grade | Together |", "|---|---|---|---|---|---|---|"]
    for p, x in a["vimshopaka"]["planets"].items():
        L.append(f"| {p} | {x['first']} | {x['first_grade']} | {x.get('elongation', '-')} | {x['second'] if x['second'] is not None else '-'} | "
                 f"{x['second_grade'] or '-'} | {x['combined']} |")
    lk = a["lookups"]
    L += ["", "### 24.6 Descriptive lookups - BJ 14, 16-20; PD 8, 9, 18; JP 8; Chamatkara Chintamani; Bhrigu Sutram", "",
          f"Lagna: {lk['lagna']['pointer']}. Birth star: {lk['birth_star']['pointer']}" + (f" - {lk['birth_star']['text']}" if lk["birth_star"]["text"] else "") + "."]
    for p, x in lk["planets"].items():
        texts = [f"{y['text']} ({y['source']})" for y in x["lookups"] if y["text"]]
        L.append(f"- {p} in {x['sign']}, house {x['house']}: " + ("; ".join(texts) if texts else "pointers only")
                 + ". See: " + "; ".join(y["pointer"] for y in x["lookups"] if not y["text"]) + ".")
    for c in lk["conjunctions"]:
        L.append(f"- Together in {c['sign']}: {' and '.join(c['planets'])}" + (f" - {c['text']}" if c["text"] else "") + f" ({c['pointer']}).")
    for q, x in lk["moon_aspects"].items():
        L.append(f"- {x['pointer']}.")
    ex = a["exposed"]
    L += ["", "### 24.7 Values computed elsewhere, printed here - bhava bala; houses from the Sun; D40, D45 (BPHS 7.1-8)", ""]
    if ex["bhava_bala"]:
        L.append("Bhava bala (rupas, rank): " + ", ".join(f"{h}: {d['rupas']} (#{d['rank']})" for h, d in ex["bhava_bala"].items()) + ".")
    L.append("Houses from the Sun: " + ", ".join(f"{h} {d['sign']}" + (f" [{', '.join(d['occupants'])}]" if d["occupants"] else "")
                                                 for h, d in ex["houses_from_sun"].items()) + ".")
    L.append("D40 / D45: " + ", ".join(f"{p} {d['D40']}/{d['D45']}" for p, d in ex["d40_d45"].items()) + f". ({ex['uses']}.)")
    ar = a["argala"]
    L += ["", "### 24.8 Argala refinements - BPHS 31.4 (weaker obstructors), 31.6 (nodes reversed), 31.8 (on planets), 31.11", "",
          "| House | Argala planets | Grade | Blocked | Changed from the plain count |", "|---|---|---|---|---|"]
    for h, r in ar["houses"].items():
        L.append(f"| {h} | {', '.join(r['planets']) or '-'} | {r['grade'] or '-'} | "
                 f"{'; '.join(str(b['from']) + ': ' + ', '.join(b['planets']) + ' by ' + ', '.join(b['obstructed_by']) for b in r['blocked']) or '-'} | "
                 f"{', '.join(r['changed']) or '-'} |")
    L.append("On the planets (31.8): " + "; ".join(f"{p} {', '.join(r['planets']) or '-'}" for p, r in ar["planets"].items()) + ".")
    L.append("On lagna, 7th and arudha (31.11): " + "; ".join(f"{k} ({r['sign']}): {', '.join(r['planets']) or '-'}"
                                                                + (" - unobstructed" if r["unobstructed_31_11"] else "") for k, r in ar["points"].items())
             + (". 'Very famous and fortunate' applies." if ar["famous_31_11"] else ". 31.11 not met."))
    L += ["", "Conventions (ours): " + " ".join(f"({i}) {c}" for i, c in enumerate(CONVENTIONS, 1)), "",
          "Set aside by the project's guardrail: " + "; ".join(f"{v} - {t}" for v, t in EXCLUDED) + ".", ""]
    return "\n".join(L)


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("usage: python3 -m engine.chart_extras DATE TIME LAT LON TZ [DAY]"); sys.exit(1)
    c = build_chart(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
    print(markdown(c, sys.argv[6] if len(sys.argv) > 6 else None))
