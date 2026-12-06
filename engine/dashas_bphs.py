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


def all_dashas(chart):
    names, conds = applicable(chart)
    return {"applicable": names, "conditions": conds,
            "star": {n: star_dasha(chart, n) for n in STAR_DASHAS},
            "sign": [narayana(chart), kendradi(chart), sudasa(chart), drig(chart), sthira(chart), trikona(chart), chakra(chart)],
            "sree_lagna": sree_lagna(chart), "notes": NOTES}


def markdown(chart, when=None):
    when = when or dt.datetime.now(chart["input"]["local"].tzinfo)
    d = all_dashas(chart); f = lambda x: x.strftime("%b %Y")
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
    L.append("")
    for k, v in d["notes"].items(): L.append(f"- {k}: {v}")
    L.append("- None of these dashas has been tested by us; Kala dasha (46.44-49) is not built - its scaling verse is unclear in our copy.")
    return "\n".join(L)


if __name__ == "__main__":
    import sys
    from engine.chart import build_chart
    a = sys.argv[1:]
    c = build_chart(a[0], a[1], float(a[2]), float(a[3]), a[4])
    print(markdown(c))
