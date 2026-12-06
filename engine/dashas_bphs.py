"""The other dashas Parashara lists in BPHS 46, and the sign dashas taught by P.V.R. Narasimha Rao (built 7 Dec 2026).

Sources (kb/sources/bphs/ch46-50.md; kb/sources/added-2026-12-07.md):
  - conditional star dashas: BPHS 46.24-43 (Shodashottari, Dwadashottari, Panchottari, Shatabdika, Chaturashiti,
    Dwisaptati, Shashtihayani, Shattrimshat). Vimshottari stays the chief (46.3, 46.14); these are cross-checks, and only
    the ones whose condition the chart meets are shown in a reading (engine.classical.star_dasha_conditions).
  - Chakra dasha: BPHS 46.50-51. Sthira, Trikona, Drig: BPHS 46.168-187.
  - Narayana (Table 40 order, years, Saturn and Ketu exceptions, antardashas), Lagna Kendradi, Sudasa, sign and
    planet strength, Sree lagna: PVR ch. 5, 15, 18-21 (modern, free from the author; lower authority).
Conventions that are OURS (not stated in what was read) are listed in NOTES and printed with the tables.
Shula and Niryana-Shula dashas are deliberately not built (used "for judging the end"; project guardrail).

Added later on 7 Dec 2026 (same notes, plus ch51-60, ch61-70, ch71-80, ch01-10 for ch. 5, brihat-jataka ch. 8):
  Karaka (46.177-178), Yogardha (46.174), Parashara's Kendradi from lagna/7th and from the atmakaraka (46.175-176),
  Rashi dasha in the star (46.188-190), Tara (46.207-209), Ashtakavarga dasha order (46.202-203), Naisargika
  (BJ 8.9; BPHS 43.16-17 / 46.201), Varnada lagna and its dasha (BPHS 5.10-15, 5.22-24; never 5.16-21),
  Vimshottari pratyantar/sukshma/prana for the running period (BPHS 51.1-2, 61.1, 62.1, 63.1), Parashara's Chara
  sub-period order with paka/bhoga signs (51.6-12), Sudarshana months and steps (74.21).
  NOT built: Manduka/Trikuta (step pattern not in the notes), Panchasvara (vowel table not in the notes).
  Deliberately excluded (guardrail): Shula/Niryana-shula, Sandhya/Pachaka, Paindi/Amshi - see NOT_BUILT.
"""
from __future__ import annotations
import datetime as dt
from engine.chart import RASHI_NAMES, RASHI_LORD, NAK_LIST, nakshatra_of
from engine import ephemeris as E

YEAR = 365.2425
NAKSPAN = 360.0 / 27
STARS = [n["name"] for n in NAK_LIST]
ODD_FOOTED = {1, 2, 3, 7, 8, 9}
MOVABLE, FIXED, DUAL = {1, 4, 7, 10}, {2, 5, 8, 11}, {3, 6, 9, 12}
EXALT = {"Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6, "Jupiter": 4, "Venus": 12, "Saturn": 7, "Rahu": 3, "Ketu": 9}
DEBIL = {p: (s + 5) % 12 + 1 for p, s in EXALT.items()}
CO_LORD = {8: ("Mars", "Ketu"), 11: ("Saturn", "Rahu")}
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

NOTES = {
    "star": "Each lord rules one star in turn from the starting star; sub-periods in proportion (lord x lord / total). "
            "Shashtihayani's star groups (3, 4, 3, 4 ...) over 27 stars: last group shortened - our convention.",
    "chakra": "Twilight = five ghatis (2 hours) either side of sunrise and sunset (BPHS 46.44-45 as read).",
    "sthira": "The 'Brahma' planet (46.171-173) is read here as the lord of the 6th, 8th or 12th from the stronger of "
              "lagna and 7th that sits in an odd sign, the one with most degrees; the clause on Saturn and the nodes and "
              "the word read as 'behind it' [?] are not applied. Order forward - our convention.",
    "trikona": "Started from the strongest of the lagna and its trines; signs taken consecutively, forward from an odd "
               "sign, backward from an even sign - our reading of 'run like Chara'.",
    "drig": "BPHS gives Drig the Sthira years (7/8/9); PVR uses the Narayana count. Both are printed; BPHS is the default.",
    "narayana": "PVR ch. 18. Sub-periods: twelve equal parts (n months each for an n-year period).",
    "karaka": "BPHS 46.177-178: from the atmakaraka through the karakas in order (seven planets by degree, highest "
              "first); years = count from the lagna to the karaka's sign, counted inclusively (karaka in the lagna = 1) "
              "- the inclusive count is our convention; the round of seven is repeated until 120 years are covered "
              "(our convention - the notes do not say what follows the seventh).",
    "yogardha": "BPHS 46.174: mean of the Chara (46.155-165, with the +/-1 of 46.165) and Sthira years, from the "
                "stronger of lagna and 7th. Order (consecutive, forward from an odd sign, backward from an even) - our "
                "convention; the notes do not give it.",
    "kendradi_bphs": "BPHS 46.175-176: from the stronger of lagna and 7th, and again from the atmakaraka's sign; "
                     "kendras, then panaparas, then apoklimas; years as in Chara. Within a group the signs run "
                     "forward from an odd seed, backward from an even one (our convention; the notes say 'by "
                     "strength', which can also be read as ordering the signs of a group by strength).",
    "rashi_in_star": "BPHS 46.188-190: lagna + (Moon's elapsed part of its star x 12) signs, added to the lagna's "
                     "longitude (our reading - it gives the same sign as the Sree lagna); forward from an odd sign, "
                     "backward from an even (stated). Years: the Chara count - our convention, the notes give none.",
    "tara": "BPHS 46.207-209: only when a planet is in a kendra. Started from the strongest planet in a kendra "
            "(strength by PVR's planet rules - ours); then the Vimshottari order and years, the nine periods named "
            "Janma ... Parama-maitra; full periods from birth with no balance - our convention.",
    "ashtakavarga": "BPHS 46.202-203: first the strongest of lagna, Sun and Moon, then the planets in its kendras, "
                    "panaparas, apoklimas by strength. 'Strongest' and 'by strength' are read here by ashtakavarga "
                    "points (SAV of the sign for lagna/Sun/Moon; the planet's own BAV points in its sign inside a "
                    "group) - our convention. The notes give no years: an ORDER only, no dates.",
    "naisargika": "Brihat Jataka 8.9 (= BPHS 43.16-17, 46.201): Moon 1, Mars 2, Mercury 9, Venus 20, Jupiter 18, "
                  "Sun 20, Saturn 50 years, from birth. These are stages of life only; the lagna's period 'at the "
                  "end' (disputed in the same verse) is not added, and no length of life is read from it.",
    "varnada": "BPHS 5.10-15: count to the lagna (odd: from Aries forward; even: from Pisces backward), the same for "
               "the hora lagna (engine.classical.special_lagnas); same parity add, else the difference; that number "
               "counted from Aries if the lagna is odd, backward from Pisces if even (the choice by the lagna's "
               "parity, the absolute difference and 0 -> 12 are our conventions). Dasha (5.10-15, 5.22-24): from "
               "the stronger of lagna and hora lagna, signs only, sub-periods by twelve. Order and years are NOT in "
               "the notes: consecutive by the seed's parity with Chara years - our convention. 5.16-21 (length of "
               "life) is never used.",
    "vimshottari_deep": "BPHS 51.1-2, 61.1, 62.1, 63.1: each level = parent x lord's years / 120, the first "
                        "sub-period the parent lord's own. Only the running chain is computed. Project rule (ch. 63 "
                        "notes): these levels last days to hours and are reference only - no dated statement rests "
                        "on them, and at an uncertain birth time they cannot be dated at all.",
    "chara_bphs": "BPHS 51.6-12: sub-periods start from the stronger of the dasha sign and its 7th, forward if that "
                  "sign is odd, backward if even; movable - one after another, fixed - every sixth, dual - kendras, "
                  "then those from the 5th, then from the 9th. Paka = the sub-period sign; bhoga = counted from it as "
                  "far as the paka has moved from the first sub-period's sign (zodiacal count, applied at the "
                  "sub-period level - our reading). Main periods: engine.dashas_extra.chara with bphs_adjust=True.",
    "sudarshana": "BPHS 74.21: each house in turn rules a year, then months, then 2.5-day steps. Months and steps "
                  "start from the house of the year (of the month) and go forward - our convention; each month is "
                  "one twelfth of the year from the birthday and each step one twelfth of the month (about 2.54 days; "
                  "the verse's 2.5 days assume a 360-day year) - our convention.",
}

NOT_BUILT = {
    "Manduka / Trikuta (46.179-180)": "the notes give the seed (stronger of lagna and 7th), the direction (forward "
        "odd, backward even) and the Sthira years, but not the step pattern the name implies (frog's jump / three "
        "peaks); a one-by-one order would be a guess.",
    "Panchasvara (46.191-194)": "the notes do not give the table of five vowels with their consonants, so the first "
        "sound of a name cannot be placed.",
    "Kala (46.44-49)": "its scaling verse is unclear in our copy.",
    "Shula / Niryana-shula (46.181-182)": "deliberately excluded - 'for judging the end' (project guardrail).",
    "Sandhya / Pachaka (46.204-206)": "deliberately excluded - a twelfth of the full life span to each house (guardrail).",
    "Paindi / Amshi (46.201; 43.6-22)": "deliberately excluded - length-of-life methods (guardrail).",
    "Varnada for length of life (5.16-21)": "deliberately excluded (guardrail); only the lagna and its dasha are built.",
}


# ------------------------------------------------------------------------------------------------- helpers
def s_add(s, n): return (s - 1 + n) % 12 + 1


def sign_aspects(s):
    """Jaimini sign aspects: movable aspects the fixed signs except the next; fixed aspects the movable except the
    previous; dual aspects the other duals."""
    if s in MOVABLE: return sorted(x for x in FIXED if x != s_add(s, 1))
    if s in FIXED: return sorted(x for x in MOVABLE if x != s_add(s, -1))
    return sorted(x for x in DUAL if x != s)


def _signs(chart):
    return {p: chart["planets"][p]["rashi"] for p in chart["planets"]}


def _in_sign(S, s): return [p for p, x in S.items() if x == s]


def _aspect_or_join(S, p, s):
    return S[p] == s or s in sign_aspects(S[p])


def planet_stronger(chart, a, b):
    """PVR ch. 15 rules 1-4 for two planets (used for the co-lords of Scorpio and Aquarius)."""
    S = _signs(chart)
    def key(p):
        joined = len(_in_sign(S, S[p])) - 1
        disp = RASHI_LORD[S[p] - 1]
        helpers = sum(1 for q in {"Jupiter", "Mercury", disp} if q != p and _aspect_or_join(S, q, S[p]))
        ex = 1 if EXALT.get(p) == S[p] else 0
        nat = 3 if S[p] in DUAL else 2 if S[p] in FIXED else 1
        return (joined, helpers, ex, nat)
    return a if key(a) >= key(b) else b


def lord_of(chart, s):
    if s in CO_LORD:
        a, b = CO_LORD[s]
        S = _signs(chart)
        if S[a] == s and S[b] != s: return b          # the lord outside the sign
        if S[b] == s and S[a] != s: return a
        return planet_stronger(chart, a, b)
    return RASHI_LORD[s - 1]


def sign_stronger(chart, a, b):
    """PVR ch. 15 sign rules 1-5 (rule 6 was not read). Ties go to the first sign."""
    S = _signs(chart)
    def key(s):
        n = len(_in_sign(S, s))
        lord = lord_of(chart, s)
        helpers = sum(1 for q in {"Jupiter", "Mercury", lord} if _aspect_or_join(S, q, s))
        ex = 1 if any(EXALT.get(p) == s for p in _in_sign(S, s)) else 0
        diff = 1 if (S[lord] % 2) != (s % 2) else 0
        nat = 3 if s in DUAL else 2 if s in FIXED else 1
        return (n, helpers, ex, diff, nat)
    return a if key(a) >= key(b) else b


def narayana_years(chart, s):
    """PVR ch. 18: count from the sign to its lord (forward if the sign is odd-footed, else backward), minus one; lord in
    the sign = 12; +1 if the lord is exalted, -1 if debilitated."""
    S = _signs(chart); lord = lord_of(chart, s); ls = S[lord]
    n = ((ls - s) % 12 if s in ODD_FOOTED else (s - ls) % 12)
    y = 12 if n == 0 else n
    if EXALT.get(lord) == ls: y += 1
    elif DEBIL.get(lord) == ls: y -= 1
    return max(y, 1) if y != 0 else 12


def sthira_years(s): return 7 if s in MOVABLE else 8 if s in FIXED else 9


def _run(seq, years, start_date, cycles=2, first_fraction=1.0):
    """Lay sign periods end to end. Second cycle (Narayana family) = 12 minus the first cycle's years."""
    out, t = [], start_date
    for c in range(cycles):
        for i, s in enumerate(seq):
            y = years[i] if c == 0 else max(12 - years[i], 0)
            if c == 0 and i == 0: y = y * first_fraction
            if y <= 0: continue
            end = t + dt.timedelta(days=y * YEAR)
            out.append({"sign": s, "sign_name": RASHI_NAMES[s - 1], "years": round(y, 2), "from": t, "to": end, "cycle": c + 1})
            t = end
    return out


# --------------------------------------------------------------------------------------------- Narayana family
def narayana_order(seed, mode="normal"):
    """PVR Table 40, generated: movable seed - consecutive; fixed - every 6th sign; dual - trines of the seed, then of
    the 10th, 7th and 4th. Forward if the 9th from the seed is odd-footed. Saturn in the seed: consecutive forward;
    Ketu in the seed: the normal pattern with the direction reversed."""
    if mode == "saturn":
        return [s_add(seed, i) for i in range(12)]
    fwd = s_add(seed, 8) in ODD_FOOTED
    if mode == "ketu": fwd = not fwd
    d = 1 if fwd else -1
    if seed in MOVABLE: return [s_add(seed, d * i) for i in range(12)]
    if seed in FIXED: return [s_add(seed, d * 5 * i) for i in range(12)]
    out = []
    for k in (0, 9, 6, 3):                    # 1st, 10th, 7th, 4th counted in the same direction
        b = s_add(seed, d * k)
        out += [b, s_add(b, d * 4), s_add(b, d * 8)]
    return out


def _mode(chart, seed):
    S = _signs(chart)
    if S["Saturn"] == seed: return "saturn"
    if S["Ketu"] == seed: return "ketu"
    return "normal"


def narayana(chart):
    lag = chart["lagna"]["rashi"]
    seed = sign_stronger(chart, lag, s_add(lag, 6))
    order = narayana_order(seed, _mode(chart, seed))
    yrs = [narayana_years(chart, s) for s in order]
    birth = chart["input"]["local"]
    return {"name": "Narayana", "seed": RASHI_NAMES[seed - 1], "mode": _mode(chart, seed),
            "periods": _run(order, yrs, birth), "source": "PVR ch. 18"}


def narayana_sub(chart, period):
    """Twelve equal sub-periods of a Narayana period (PVR pp.237-238)."""
    s = period["sign"]
    seed = sign_stronger(chart, s, s_add(s, 6))
    start = _signs(chart)[lord_of(chart, seed)]
    S = _signs(chart)
    fwd = start % 2 == 1
    if S["Saturn"] == seed: fwd = True
    elif S["Ketu"] == seed: fwd = not fwd
    seq = [s_add(start, (1 if fwd else -1) * i) for i in range(12)]
    step = (period["to"] - period["from"]) / 12
    return [{"sign_name": RASHI_NAMES[x - 1], "from": period["from"] + step * i, "to": period["from"] + step * (i + 1)}
            for i, x in enumerate(seq)]


def _kendra_order(start, fwd):
    d = 1 if fwd else -1
    return [s_add(start, d * k) for g in (0, 1, 2) for k in (g, g + 3, g + 6, g + 9)]


def kendradi(chart):
    """Lagna Kendradi rasi dasha (PVR ch. 19): from the stronger of lagna and 7th; kendras, then panaparas, then
    apoklimas; forward from an odd sign; Saturn in the seed forward, Ketu reverses. Years by the Narayana count."""
    lag = chart["lagna"]["rashi"]; seed = sign_stronger(chart, lag, s_add(lag, 6))
    fwd = seed % 2 == 1; m = _mode(chart, seed)
    if m == "saturn": fwd = True
    elif m == "ketu": fwd = not fwd
    order = _kendra_order(seed, fwd)
    return {"name": "Lagna Kendradi", "seed": RASHI_NAMES[seed - 1],
            "periods": _run(order, [narayana_years(chart, s) for s in order], chart["input"]["local"]), "source": "PVR ch. 19"}


def sree_lagna(chart):
    """PVR ch. 5: lagna + (fraction of the Moon's star traversed) x 360."""
    _, _, frac = nakshatra_of(chart["planets"]["Moon"]["lon"])
    lon = (chart["lagna"]["lon"] + frac * 360.0) % 360.0
    sg = int(lon // 30) + 1
    return {"lon": round(lon, 4), "sign": sg, "sign_name": RASHI_NAMES[sg - 1], "deg": round(lon % 30, 2),
            "house": (sg - chart["lagna"]["rashi"]) % 12 + 1, "source": "PVR ch. 5"}


def sudasa(chart):
    """PVR ch. 20: from the sign of the Sree lagna, kendras/panaparas/apoklimas, forward from an odd sign; Narayana
    years; the first period is cut to the part of the sign the Sree lagna has still to cross."""
    sl = sree_lagna(chart); s0 = sl["sign"]
    order = _kendra_order(s0, s0 % 2 == 1)
    frac = (30 - sl["deg"]) / 30.0
    return {"name": "Sudasa", "seed": sl["sign_name"], "first_fraction": round(frac, 4),
            "periods": _run(order, [narayana_years(chart, s) for s in order], chart["input"]["local"], first_fraction=frac),
            "source": "PVR ch. 20"}


def drig_order(lagna):
    """BPHS 46.185-187 / PVR ch. 21: the 9th and the signs it aspects, then the 10th, then the 11th; each group
    forward if its first sign is odd-footed, else backward."""
    out = []
    for h in (9, 10, 11):
        b = s_add(lagna, h - 1); fwd = b in ODD_FOOTED; asp = set(sign_aspects(b))
        grp = [b]
        for i in range(1, 12):
            x = s_add(b, i if fwd else -i)
            if x in asp: grp.append(x)
        out += grp
    return out


def drig(chart, years="bphs"):
    order = drig_order(chart["lagna"]["rashi"])
    yrs = [sthira_years(s) for s in order] if years == "bphs" else [narayana_years(chart, s) for s in order]
    return {"name": "Drig", "seed": RASHI_NAMES[order[0] - 1], "years_rule": "BPHS (Sthira years)" if years == "bphs" else "PVR (Narayana count)",
            "periods": _run(order, yrs, chart["input"]["local"], cycles=1), "source": "BPHS 46.185-187; PVR ch. 21",
            "note": NOTES["drig"]}


# ----------------------------------------------------------------------------------------- other BPHS sign dashas
def _ak(chart):
    P = chart["planets"]
    return max(SEVEN, key=lambda p: P[p]["deg"])


def sthira(chart):
    lag = chart["lagna"]["rashi"]; ref = sign_stronger(chart, lag, s_add(lag, 6)); S = _signs(chart); P = chart["planets"]
    cands = []
    for h in (6, 8, 12):
        l = RASHI_LORD[s_add(ref, h - 1) - 1]
        if S[l] % 2 == 1 and l in SEVEN: cands.append(l)
    if cands:
        brahma = max(cands, key=lambda p: P[p]["deg"])
    else:
        brahma = RASHI_LORD[s_add(S[_ak(chart)], 7) - 1]       # 8th lord from the atmakaraka (46.172)
    start = S[brahma]
    order = [s_add(start, i) for i in range(12)]
    return {"name": "Sthira", "brahma": brahma, "seed": RASHI_NAMES[start - 1],
            "periods": _run(order, [sthira_years(s) for s in order], chart["input"]["local"], cycles=1),
            "source": "BPHS 46.168-173", "note": NOTES["sthira"]}


def trikona(chart):
    lag = chart["lagna"]["rashi"]
    a = sign_stronger(chart, lag, s_add(lag, 4)); start = sign_stronger(chart, a, s_add(lag, 8))
    fwd = start % 2 == 1
    order = [s_add(start, i if fwd else -i) for i in range(12)]
    return {"name": "Trikona", "seed": RASHI_NAMES[start - 1],
            "periods": _run(order, [narayana_years(chart, s) for s in order], chart["input"]["local"], cycles=1),
            "source": "BPHS 46.183-184", "note": NOTES["trikona"]}


def birth_time_kind(chart):
    i = chart["input"]; jd = i["jd_ut"]
    rise, sset = E.sun_times(jd, i["lat"], i["lon"])
    p_rise, p_set = E.sun_times(jd - 1.0, i["lat"], i["lon"])
    tw = 2.0 / 24
    if any(abs(jd - x) <= tw for x in (rise, sset, p_rise, p_set)): return "twilight"
    return "day" if rise <= jd <= sset else "night"


def chakra(chart):
    """BPHS 46.50-51: night birth from the lagna sign, day birth from the sign of the lagna lord, twilight from the
    2nd house; ten years a sign, in order."""
    kind = birth_time_kind(chart); lag = chart["lagna"]["rashi"]
    start = lag if kind == "night" else _signs(chart)[RASHI_LORD[lag - 1]] if kind == "day" else s_add(lag, 1)
    order = [s_add(start, i) for i in range(12)]
    return {"name": "Chakra", "birth": kind, "seed": RASHI_NAMES[start - 1],
            "periods": _run(order, [10] * 12, chart["input"]["local"], cycles=1), "source": "BPHS 46.50-51",
            "note": NOTES["chakra"]}


# ------------------------------------------------------------------------------------- conditional star dashas
STAR_DASHAS = {
    # name: (start star index 1-27 or 'to_revati', lords, years, condition text)
    "Shodashottari": (8, ["Sun", "Mars", "Jupiter", "Saturn", "Ketu", "Moon", "Mercury", "Venus"],
                      [11, 12, 13, 14, 15, 16, 17, 18], "BPHS 46.24-26"),
    "Dwadashottari": ("to_revati", ["Sun", "Jupiter", "Ketu", "Mercury", "Rahu", "Mars", "Saturn", "Moon"],
                      [7, 9, 11, 13, 15, 17, 19, 21], "BPHS 46.27-28"),
    "Panchottari": (17, ["Sun", "Mercury", "Saturn", "Mars", "Venus", "Moon", "Jupiter"],
                    [12, 13, 14, 15, 16, 17, 18], "BPHS 46.29-31"),
    "Shatabdika": (27, ["Sun", "Moon", "Venus", "Mercury", "Jupiter", "Mars", "Saturn"],
                   [5, 5, 10, 10, 20, 20, 30], "BPHS 46.32-34"),
    "Chaturashiti": (15, ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"], [12] * 7, "BPHS 46.35-36"),
    "Dwisaptati": (19, ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"], [9] * 8, "BPHS 46.37-39"),
    "Shashtihayani": ("groups", ["Jupiter", "Sun", "Mars", "Moon", "Mercury", "Venus", "Saturn", "Rahu"],
                      [10, 10, 10, 6, 6, 6, 6, 6], "BPHS 46.40-41"),
    "Shattrimshat": (22, ["Moon", "Sun", "Jupiter", "Mars", "Mercury", "Saturn", "Venus", "Rahu"],
                     [1, 2, 3, 4, 5, 6, 7, 8], "BPHS 46.42-43"),
}


def star_dasha(chart, name, levels=2):
    start, lords, years, src = STAR_DASHAS[name]
    star, _, frac = nakshatra_of(chart["planets"]["Moon"]["lon"])
    n = len(lords); total = sum(years)
    if start == "to_revati":
        k = (27 - star) % 27 + 1; idx = (k - 1) % n; spent = frac
    elif start == "groups":                     # Ashwini, groups of 3, 4, 3, 4 ...
        bounds, acc = [], 0
        for i in range(n):
            g = 3 if i % 2 == 0 else 4
            bounds.append((acc + 1, min(acc + g, 27))); acc += g
        idx = next(i for i, (a, b) in enumerate(bounds) if a <= star <= b)
        a, b = bounds[idx]; spent = ((star - a) + frac) / (b - a + 1)
    else:
        k = (star - start) % 27 + 1; idx = (k - 1) % n; spent = frac
    t = chart["input"]["local"]; out = []
    for j in range(n * 2):
        i = (idx + j) % n; y = years[i] * ((1 - spent) if j == 0 else 1)
        end = t + dt.timedelta(days=y * YEAR)
        per = {"lord": lords[i], "years": round(y, 2), "from": t, "to": end}
        if levels > 1:
            full_start = t - dt.timedelta(days=years[i] * spent * YEAR) if j == 0 else t
            subs, u = [], full_start
            for q in range(n):
                li = (i + q) % n; sy = years[i] * years[li] / total
                ue = u + dt.timedelta(days=sy * YEAR)
                if ue > t: subs.append({"lord": lords[li], "from": max(u, t), "to": ue})
                u = ue
            per["subs"] = subs
        out.append(per); t = end
    return {"name": name, "total": total, "start_lord": lords[idx], "periods": out, "source": src, "note": NOTES["star"]}


def current(periods, when):
    for p in periods:
        if p["from"] <= when < p["to"]: return p
    return None


def applicable(chart):
    """Names of the conditional dashas whose condition the chart meets (BPHS 46), via classical.star_dasha_conditions."""
    from engine.classical import star_dasha_conditions
    kind = birth_time_kind(chart)
    sun, moon = chart["planets"]["Sun"]["lon"], chart["planets"]["Moon"]["lon"]
    bright = ((moon - sun) % 360) < 180
    conds = star_dasha_conditions(chart, kind == "day", bright)
    return sorted({c.split(" (")[0] for c in conds}), conds


# ===================================================================== added later 7 Dec 2026 (see module doc)
NINE = SEVEN + ["Rahu", "Ketu"]
VIM_YEAR = 365.25                       # engine.chart.vimshottari uses this year length; kept for nesting
TARA_NAMES = ["Janma", "Sampat", "Vipat", "Kshema", "Pratyari", "Sadhaka", "Vadha", "Maitra", "Parama-maitra"]
NAISARGIKA = [("Moon", 1), ("Mars", 2), ("Mercury", 9), ("Venus", 20), ("Jupiter", 18), ("Sun", 20), ("Saturn", 50)]


def _lay(rows, start):
    """rows: dicts with 'years' (and 'label', maybe 'sign'); adds from/to end to end; zero-year rows are skipped."""
    out, t = [], start
    for r in rows:
        if r["years"] <= 0: continue
        end = t + dt.timedelta(days=r["years"] * YEAR)
        out.append(dict(r, years=round(r["years"], 2), **{"from": t, "to": end})); t = end
    return out


def _sign_rows(order, years):
    return [{"sign": s, "sign_name": RASHI_NAMES[s - 1], "label": RASHI_NAMES[s - 1], "years": y}
            for s, y in zip(order, years)]


def _consecutive(start):
    """Forward from an odd sign, backward from an even sign."""
    d = 1 if start % 2 == 1 else -1
    return [s_add(start, d * i) for i in range(12)]


def chara_years(chart, s):
    """Parashara's Chara count for sign s (1..12): engine.dashas_extra rules with the +/-1 of BPHS 46.165."""
    from engine.dashas_extra import _chara_years
    so = {p: x - 1 for p, x in _signs(chart).items()}
    return _chara_years(s - 1, so, [], bphs_adjust=True)


def karaka_dasha(chart):
    """BPHS 46.177-178."""
    S = _signs(chart); P = chart["planets"]; lag = chart["lagna"]["rashi"]
    order = sorted(SEVEN, key=lambda p: -P[p]["deg"])
    tags = ["AK", "AmK", "BK", "MK", "PiK", "GK", "DK"]
    rows = [{"planet": p, "karaka": k, "sign": S[p], "sign_name": RASHI_NAMES[S[p] - 1],
             "label": f"{k} {p} ({RASHI_NAMES[S[p] - 1]})", "years": (S[p] - lag) % 12 + 1} for k, p in zip(tags, order)]
    total = sum(r["years"] for r in rows)
    rounds = [dict(r, cycle=c + 1) for c in range(-(-120 // total)) for r in rows]    # repeat to cover 120 years
    per = _lay(rounds, chart["input"]["local"])
    return {"name": "Karaka", "seed": f"AK {order[0]}", "total": total, "periods": per,
            "source": "BPHS 46.177-178", "note": NOTES["karaka"]}


def yogardha(chart):
    """BPHS 46.174."""
    lag = chart["lagna"]["rashi"]; seed = sign_stronger(chart, lag, s_add(lag, 6))
    order = _consecutive(seed)
    yrs = [(chara_years(chart, s) + sthira_years(s)) / 2.0 for s in order]
    return {"name": "Yogardha", "seed": RASHI_NAMES[seed - 1],
            "periods": _lay(_sign_rows(order, yrs), chart["input"]["local"]), "source": "BPHS 46.174",
            "note": NOTES["yogardha"]}


def kendradi_bphs(chart, from_ak=False):
    """BPHS 46.175-176: from the stronger of lagna and 7th, or (from_ak=True) from the atmakaraka's sign."""
    if from_ak:
        seed = _signs(chart)[_ak(chart)]; tag = f"from AK {_ak(chart)}"
    else:
        lag = chart["lagna"]["rashi"]; seed = sign_stronger(chart, lag, s_add(lag, 6)); tag = "from lagna/7th"
    order = _kendra_order(seed, seed % 2 == 1)
    return {"name": f"Kendradi BPHS ({tag})", "seed": RASHI_NAMES[seed - 1],
            "periods": _lay(_sign_rows(order, [chara_years(chart, s) for s in order]), chart["input"]["local"]),
            "source": "BPHS 46.175-176", "note": NOTES["kendradi_bphs"]}


def rashi_in_star(chart):
    """BPHS 46.188-190."""
    _, _, frac = nakshatra_of(chart["planets"]["Moon"]["lon"])
    lon = (chart["lagna"]["lon"] + frac * 12 * 30.0) % 360.0
    start = int(lon // 30) + 1
    order = _consecutive(start)
    return {"name": "Rashi (in the star)", "seed": RASHI_NAMES[start - 1], "signs_added": round(frac * 12, 3),
            "periods": _lay(_sign_rows(order, [chara_years(chart, s) for s in order]), chart["input"]["local"]),
            "source": "BPHS 46.188-190", "note": NOTES["rashi_in_star"]}


def tara_dasha(chart):
    """BPHS 46.207-209. Returns applies=False (and no periods) when no planet is in a kendra."""
    from engine.chart import NAK as _NAK
    kend = [p for p in NINE if (chart["planets"][p]["rashi"] - chart["lagna"]["rashi"]) % 12 in (0, 3, 6, 9)]
    if not kend:
        return {"name": "Tara", "applies": False, "periods": [], "source": "BPHS 46.207-209", "note": NOTES["tara"]}
    best = kend[0]
    for p in kend[1:]: best = planet_stronger(chart, best, p)
    order, years = _NAK["vimshottari_order"], _NAK["vimshottari_years"]
    i = order.index(best)
    rows = [{"tara": TARA_NAMES[k], "lord": order[(i + k) % 9], "label": f"{TARA_NAMES[k]} ({order[(i + k) % 9]})",
             "years": years[order[(i + k) % 9]]} for k in range(9)]
    return {"name": "Tara", "applies": True, "kendra_planets": kend, "seed": best, "total": 120,
            "periods": _lay(rows, chart["input"]["local"]), "source": "BPHS 46.207-209", "note": NOTES["tara"]}


def ashtakavarga_dasha(chart):
    """BPHS 46.202-203: the ORDER only (no years in the notes), with the points used to rank."""
    from engine.ashtakavarga import ashtakavarga
    av = ashtakavarga(chart); S = _signs(chart)
    cand = [("Lagna", chart["lagna"]["rashi"]), ("Sun", S["Sun"]), ("Moon", S["Moon"])]
    first, fs = max(cand, key=lambda x: av["sav"][x[1] - 1])            # ties keep lagna, Sun, Moon order
    rest = [p for p in SEVEN if p != first]
    out = [{"who": first, "sign_name": RASHI_NAMES[fs - 1], "group": "start", "sav": av["sav"][fs - 1],
            "bav": av["bav"][first][fs - 1] if first in av["bav"] else None}]
    for gname, hs in (("kendra", (0, 3, 6, 9)), ("panapara", (1, 4, 7, 10)), ("apoklima", (2, 5, 8, 11))):
        grp = [p for p in rest if (S[p] - fs) % 12 in hs]
        grp.sort(key=lambda p: (-av["bav"][p][S[p] - 1], -chart["planets"][p]["deg"]))
        out += [{"who": p, "sign_name": RASHI_NAMES[S[p] - 1], "group": gname, "sav": av["sav"][S[p] - 1],
                 "bav": av["bav"][p][S[p] - 1]} for p in grp]
    return {"name": "Ashtakavarga", "seed": first, "order": out, "periods": [], "source": "BPHS 46.202-203",
            "note": NOTES["ashtakavarga"]}


def naisargika(chart):
    """Brihat Jataka 8.9; BPHS 43.16-17 / 46.201."""
    rows = [{"lord": p, "label": p, "years": y} for p, y in NAISARGIKA]
    return {"name": "Naisargika", "seed": "Moon", "total": sum(y for _, y in NAISARGIKA),
            "periods": _lay(rows, chart["input"]["local"]), "source": "Brihat Jataka 8.9; BPHS 43.16-17, 46.201",
            "note": NOTES["naisargika"]}


def varnada_number(lagna_sign, hora_sign):
    """BPHS 5.10-15 arithmetic on two sign numbers (1..12); returns the Varnada sign (1..12)."""
    cnt = lambda s: s if s % 2 == 1 else 13 - s
    n = cnt(lagna_sign) + cnt(hora_sign) if lagna_sign % 2 == hora_sign % 2 else abs(cnt(lagna_sign) - cnt(hora_sign))
    n = n % 12 or 12
    return n if lagna_sign % 2 == 1 else 13 - n


def varnada(chart):
    """BPHS 5.10-15 (lagna) and 5.22-24 (dasha). Never 5.16-21."""
    from engine.classical import special_lagnas
    lag = chart["lagna"]["rashi"]; hl = special_lagnas(chart)["hora_lagna"]["sign"]
    vl = varnada_number(lag, hl)
    seed = sign_stronger(chart, lag, hl)
    order = _consecutive(seed)
    return {"name": "Varnada", "varnada_lagna": RASHI_NAMES[vl - 1], "varnada_sign": vl,
            "varnada_house": (vl - lag) % 12 + 1, "hora_lagna": RASHI_NAMES[hl - 1], "seed": RASHI_NAMES[seed - 1],
            "periods": _lay(_sign_rows(order, [chara_years(chart, s) for s in order]), chart["input"]["local"]),
            "source": "BPHS 5.10-15, 5.22-24", "note": NOTES["varnada"]}


def vimshottari_deep(chart, when):
    """The five running Vimshottari levels at `when` (maha, antar, pratyantar, sukshma, prana) with dates.
    Levels 1-2 from engine.chart.vimshottari; 3-5 by BPHS 61.1, 62.1, 63.1 (parent x years / 120, own lord first,
    51.2). 'from' is clipped to birth for the first maha. Returns None outside the 120 years."""
    from engine.chart import vimshottari, NAK as _NAK
    order, years = _NAK["vimshottari_order"], _NAK["vimshottari_years"]
    birth = chart["input"]["local"]
    mds = vimshottari(chart["planets"]["Moon"]["lon"], birth, levels=2)
    md = next((m for m in mds if m["start"] <= when < m["end"]), None)
    if md is None: return None
    ad = next(a for a in md["antar"] if a["start"] <= when < a["end"])
    day = lambda y: dt.timedelta(days=y * VIM_YEAR)
    out = [{"level": "maha", "lord": md["lord"], "from": md["start"], "to": md["end"], "years": years[md["lord"]]}]
    span = years[md["lord"]] * years[ad["lord"]] / 120.0
    out.append({"level": "antar", "lord": ad["lord"], "from": ad["start"], "to": ad["end"], "years": span})
    lord, t0 = ad["lord"], ad["end"] - day(span)                         # full (unclipped) start of the antar
    for name in ("pratyantar", "sukshma", "prana"):
        i = order.index(lord); t = t0
        for k in range(9):
            c = order[(i + k) % 9]; cs = span * years[c] / 120.0; e = t + day(cs)
            if when < e or k == 8: break
            t = e
        out.append({"level": name, "lord": c, "from": max(t, birth), "to": e, "years": cs})
        lord, t0, span = c, t, cs
    return out


def chara_sub_order_bphs(chart, s):
    """BPHS 51.6-9: the twelve sub-period signs of the dasha of sign s."""
    start = sign_stronger(chart, s, s_add(s, 6)); d = 1 if start % 2 == 1 else -1
    if start in MOVABLE: return [s_add(start, d * i) for i in range(12)]
    if start in FIXED: return [s_add(start, d * 5 * i) for i in range(12)]
    return [s_add(s_add(start, d * b), d * k) for b in (0, 4, 8) for k in (0, 3, 6, 9)]


def paka_bhoga(signs):
    """BPHS 51.10-12: [(paka, bhoga)] for a run of signs; the first pair is the same sign."""
    return [(s, s_add(s, (s - signs[0]) % 12)) for s in signs]


def chara_bphs(chart):
    """Chara main periods from engine.dashas_extra.chara (Parashara's +/-1 applied) with Parashara's sub-period
    order (51.6-9) and paka/bhoga signs (51.10-12), beside the K.N. Rao order kept in dashas_extra."""
    from engine.dashas_extra import chara, RASHI as XR
    res = chara(chart["lagna"]["rashi"], _signs(chart), chart["input"]["local"], bphs_adjust=True)
    per = []
    for m in res["maha"]:
        s = XR.index(m["sign"]) + 1
        subs_signs = chara_sub_order_bphs(chart, s); step = (m["end"] - m["start"]) / 12
        subs = [{"sign": x, "sign_name": RASHI_NAMES[x - 1], "paka": RASHI_NAMES[p - 1], "bhoga": RASHI_NAMES[b - 1],
                 "from": m["start"] + step * i, "to": m["start"] + step * (i + 1)}
                for i, (x, (p, b)) in enumerate(zip(subs_signs, paka_bhoga(subs_signs)))]
        per.append({"sign": s, "sign_name": RASHI_NAMES[s - 1], "label": RASHI_NAMES[s - 1], "years": m["years"],
                    "from": m["start"], "to": m["end"], "subs": subs,
                    "subs_knrao": [a["sign"] for a in m["antar"]]})
    return {"name": "Chara (BPHS sub-periods)", "seed": RASHI_NAMES[chart["lagna"]["rashi"] - 1], "periods": per,
            "source": "BPHS 46.155-167, 51.6-12", "note": NOTES["chara_bphs"], "co_lord_notes": res["notes"]}


def _sud_split(start, end, first_house, chart):
    refs = {"lagna": chart["lagna"]["rashi"], "Moon": chart["planets"]["Moon"]["rashi"], "Sun": chart["planets"]["Sun"]["rashi"]}
    step = (end - start) / 12; out = []
    for k in range(12):
        h = (first_house - 1 + k) % 12 + 1
        out.append({"house": h, "from": start + step * k, "to": start + step * (k + 1) if k < 11 else end,
                    "signs": {r: RASHI_NAMES[s_add(s, h - 1) - 1] for r, s in refs.items()}})
    return out


def sudarshana_months(chart, when):
    """BPHS 74.21: the running Sudarshana year (engine.parashara_extra.sudarshana_table), its twelve months and the
    twelve steps (about 2.5 days each) of the running month."""
    from engine.parashara_extra import sudarshana_table
    birth = chart["input"]["local"]
    age = int((when - birth).total_seconds() / 86400.0 / YEAR)
    ys = birth + dt.timedelta(days=age * YEAR); ye = birth + dt.timedelta(days=(age + 1) * YEAR)
    tab = sudarshana_table(chart, age, 1); row = tab["rows"][0]
    months = _sud_split(ys, ye, row["house"], chart)
    mi = next((i for i, m in enumerate(months) if m["from"] <= when < m["to"]), 11)
    steps = _sud_split(months[mi]["from"], months[mi]["to"], months[mi]["house"], chart)
    si = next((i for i, x in enumerate(steps) if x["from"] <= when < x["to"]), 11)
    return {"year": row, "year_from": ys, "year_to": ye, "applies": tab["applies"], "months": months,
            "month_index": mi, "steps": steps, "step_index": si, "source": "BPHS 74.21", "note": NOTES["sudarshana"]}


def more_dashas(chart):
    """The dated dashas added later on 7 Dec 2026, in print order."""
    return [karaka_dasha(chart), yogardha(chart), kendradi_bphs(chart), kendradi_bphs(chart, from_ak=True),
            rashi_in_star(chart), tara_dasha(chart), naisargika(chart), varnada(chart), chara_bphs(chart)]


def all_dashas(chart, when=None):
    names, conds = applicable(chart)
    when = when or dt.datetime.now(chart["input"]["local"].tzinfo)
    more = more_dashas(chart)
    return {"applicable": names, "conditions": conds,
            "star": {n: star_dasha(chart, n) for n in STAR_DASHAS},
            "sign": [narayana(chart), kendradi(chart), sudasa(chart), drig(chart), sthira(chart), trikona(chart), chakra(chart)],
            "sree_lagna": sree_lagna(chart), "notes": NOTES,
            # added later 7 Dec 2026
            "more": more, "karaka": more[0], "yogardha": more[1], "kendradi_bphs": more[2:4], "rashi_in_star": more[4],
            "tara": more[5], "naisargika": more[6], "varnada": more[7], "chara_bphs": more[8],
            "ashtakavarga_dasha": ashtakavarga_dasha(chart), "vimshottari_deep": vimshottari_deep(chart, when),
            "sudarshana": sudarshana_months(chart, when), "not_built": NOT_BUILT}


def markdown(chart, when=None):
    when = when or dt.datetime.now(chart["input"]["local"].tzinfo)
    d = all_dashas(chart, when); f = lambda x: x.strftime("%b %Y")
    sl = d["sree_lagna"]
    L = ["\n## 17. Other dashas (built 7 Dec 2026) - cross-checks only; Vimshottari stays the chief (BPHS 46.3)\n",
         f"Sree lagna (PVR ch. 5): {sl['sign_name']} {sl['deg']} deg, house {sl['house']} from the lagna.  ",
         "Conditional star dashas whose condition this chart meets: " + (", ".join(d["applicable"]) or "none") + ".\n",
         "| Dasha | Source | Running now | From | To | Next |", "|---|---|---|---|---|---|"]
    for n, x in d["star"].items():
        cur = current(x["periods"], when)
        if not cur: continue
        nxt = x["periods"][x["periods"].index(cur) + 1]["lord"] if x["periods"].index(cur) + 1 < len(x["periods"]) else ""
        mark = " (applies)" if n in d["applicable"] else ""
        L.append(f"| {n}{mark} | {x['source']} | {cur['lord']} | {f(cur['from'])} | {f(cur['to'])} | {nxt} |")
    for x in d["sign"]:
        cur = current(x["periods"], when)
        if not cur: continue
        i = x["periods"].index(cur); nxt = x["periods"][i + 1]["sign_name"] if i + 1 < len(x["periods"]) else ""
        L.append(f"| {x['name']} (from {x['seed']}) | {x['source']} | {cur['sign_name']} | {f(cur['from'])} | {f(cur['to'])} | {nxt} |")
    for x in d["more"]:                                                   # added later 7 Dec 2026
        if not x["periods"]:
            continue
        cur = current(x["periods"], when)
        if not cur: continue
        i = x["periods"].index(cur); nxt = x["periods"][i + 1]["label"] if i + 1 < len(x["periods"]) else ""
        run = cur["label"]
        sub = current(cur.get("subs", []), when)
        if sub: run += f" / {sub['sign_name']} (paka {sub['paka']}, bhoga {sub['bhoga']})"
        L.append(f"| {x['name']} (from {x['seed']}) | {x['source']} | {run} | {f(cur['from'])} | {f(cur['to'])} | {nxt} |")
    L.append("")
    t = d["tara"]
    L.append("Tara dasha (BPHS 46.207-209): " + ("applies - planets in kendras: " + ", ".join(t["kendra_planets"]) +
             f"; started from {t['seed']}." if t["applies"] else "does not apply - no planet in a kendra."))
    v = d["varnada"]
    L.append(f"Varnada lagna (BPHS 5.10-15): {v['varnada_lagna']}, house {v['varnada_house']} (hora lagna "
             f"{v['hora_lagna']}); its dasha runs from {v['seed']}. Its length-of-life use (5.16-21) is not applied.")
    a = d["ashtakavarga_dasha"]
    L.append("Ashtakavarga dasha order (BPHS 46.202-203; order only, no years in our notes): " +
             " > ".join(f"{o['who']} ({o['sign_name']}, SAV {o['sav']}" + (f", own {o['bav']}" if o["bav"] is not None else "") + ")"
                        for o in a["order"]) + ".")
    deep = d["vimshottari_deep"]
    if deep:
        g = lambda x: x.strftime("%d %b %Y %H:%M")
        L.append("\nVimshottari, all five running levels (BPHS 61-63; reference only - no dated statement rests on levels 3-5):\n")
        L += ["| Level | Lord | From | To |", "|---|---|---|---|"]
        L += [f"| {r['level']} | {r['lord']} | {g(r['from'])} | {g(r['to'])} |" for r in deep]
    s = d["sudarshana"]; m = s["months"][s["month_index"]]; st = s["steps"][s["step_index"]]
    hs = lambda r: ", ".join(f"{k} {v}" for k, v in r["signs"].items())
    L.append(f"\nSudarshana (BPHS 74.21; three rings {'apply' if s['applies'] else 'do not apply (74.18-20) - read from the lagna'}): "
             f"year house {s['year']['house']} ({s['year_from'].strftime('%d %b %Y')} - {s['year_to'].strftime('%d %b %Y')}); "
             f"month house {m['house']} ({hs(m)}) to {m['to'].strftime('%d %b %Y')}; "
             f"step house {st['house']} ({hs(st)}) to {st['to'].strftime('%d %b %Y')}.\n")
    for k, v in d["notes"].items(): L.append(f"- {k}: {v}")
    L.append("- None of these dashas has been tested by us.")
    L.append("- Not built:")
    L += [f"  - {k}: {v}" for k, v in d["not_built"].items()]
    return "\n".join(L)


if __name__ == "__main__":
    import sys
    from engine.chart import build_chart
    a = sys.argv[1:]
    c = build_chart(a[0], a[1], float(a[2]), float(a[3]), a[4])
    print(markdown(c))
