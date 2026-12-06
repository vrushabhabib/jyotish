"""Tajika - the annual chart (varshaphala). Built 7 Dec 2026 from P.V.R. Narasimha Rao, ch. 27-30 (free from the author;
modern, lower authority). Tajika Neelakanthi itself has no free text yet. See kb/sources/added-2026-12-07.md.

    python3 -m engine.tajika DATE TIME LAT LON TZ --year 2027

What is computed: the moment of the Sun's return; the year's chart at the birthplace; Muntha; the five candidates for the
year lord and the selection; Tajika aspects and yogas; Harsha bala; Panchavargeeya bala (with the Hadda part, PVR Table 72); 36 sahams; Mudda and Patyayini dashas.
Nothing here has been tested by us. Death-related sahams (Mrityu, Apamrityu) are computed for completeness but the
reading guardrail forbids stating them.
"""
from __future__ import annotations
import argparse, datetime as dt
from zoneinfo import ZoneInfo
from engine import ephemeris as E
from engine.chart import build_chart, RASHI_NAMES, RASHI_LORD, RAS, NAK_LIST, nakshatra_of, varga_rashi

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
ORB = {"Sun": 15, "Moon": 12, "Mars": 8, "Mercury": 7, "Jupiter": 9, "Venus": 7, "Saturn": 9}
SPEED_RANK = {"Saturn": 0, "Rahu": 1, "Ketu": 1, "Jupiter": 2, "Mars": 3, "Sun": 4, "Venus": 5, "Mercury": 6, "Moon": 7}
DEEP_EXALT = {"Sun": 10, "Moon": 33, "Mars": 298, "Mercury": 165, "Jupiter": 95, "Venus": 357, "Saturn": 200}
TRIRAASI = {1: ("Sun", "Jupiter"), 2: ("Venus", "Moon"), 3: ("Saturn", "Mercury"), 4: ("Venus", "Mars"), 5: ("Jupiter", "Sun"),
            6: ("Moon", "Venus"), 7: ("Mercury", "Saturn"), 8: ("Mars", "Venus"), 9: ("Saturn", "Saturn"),
            10: ("Mars", "Mars"), 11: ("Jupiter", "Jupiter"), 12: ("Moon", "Moon")}
HARSHA_HOUSE = {"Sun": 9, "Moon": 3, "Mars": 6, "Mercury": 1, "Jupiter": 11, "Venus": 5, "Saturn": 12}
FEMININE = {"Moon", "Mercury", "Venus", "Saturn"}
MUDDA_DAYS = [("Sun", 18), ("Moon", 30), ("Mars", 21), ("Rahu", 54), ("Jupiter", 48), ("Saturn", 57), ("Mercury", 51),
              ("Ketu", 21), ("Venus", 60)]
MUDDA_NUM = {p: i + 1 for i, (p, _) in enumerate(MUDDA_DAYS)}
MUNTHA_EFFECT = {9: "excellent", 10: "excellent", 11: "excellent", 1: "good", 2: "good", 3: "good", 5: "good",
                 6: "bad", 8: "bad", 12: "bad", 4: "disputes, loss of position", 7: "trouble in marriage"}
ASPECT = {5: ("trine", "strong benefic"), 9: ("trine", "strong benefic"), 3: ("sextile", "weak benefic"),
          11: ("sextile", "weak benefic"), 4: ("square", "weak malefic"), 10: ("square", "weak malefic"),
          1: ("conjunction", "strong malefic"), 7: ("opposition", "strong malefic")}
NO_REVERSE = {"Bhratri", "Mrityu", "Paradesa", "Artha", "Vyapara", "Labha"}
NEVER_SPOKEN = {"Mrityu", "Apamrityu", "Roga"}


HADDA = {   # PVR ch. 28 Table 72 (p. 378): (upper degree, planet) per sign
    1: [(6, "Jupiter"), (12, "Venus"), (20, "Mercury"), (25, "Mars"), (30, "Saturn")],
    2: [(8, "Venus"), (14, "Mercury"), (22, "Jupiter"), (27, "Saturn"), (30, "Mars")],
    3: [(6, "Mercury"), (12, "Venus"), (17, "Jupiter"), (24, "Mars"), (30, "Saturn")],
    4: [(7, "Mars"), (13, "Venus"), (19, "Mercury"), (26, "Jupiter"), (30, "Saturn")],
    5: [(6, "Jupiter"), (11, "Venus"), (18, "Saturn"), (24, "Mercury"), (30, "Mars")],
    6: [(7, "Mercury"), (17, "Venus"), (21, "Jupiter"), (28, "Mars"), (30, "Saturn")],
    7: [(6, "Saturn"), (14, "Mercury"), (21, "Jupiter"), (28, "Venus"), (30, "Mars")],
    8: [(7, "Mars"), (11, "Venus"), (19, "Mercury"), (24, "Jupiter"), (30, "Saturn")],
    9: [(12, "Jupiter"), (17, "Venus"), (21, "Mercury"), (26, "Mars"), (30, "Saturn")],
    10: [(7, "Mercury"), (14, "Jupiter"), (22, "Venus"), (26, "Saturn"), (30, "Mars")],
    11: [(7, "Mercury"), (13, "Venus"), (20, "Jupiter"), (25, "Mars"), (30, "Saturn")],
    12: [(12, "Venus"), (16, "Jupiter"), (19, "Mercury"), (28, "Mars"), (30, "Saturn")],
}


def hadda_lord(lon):
    s = int(lon % 360 // 30) + 1; d = lon % 30
    return next(p for up, p in HADDA[s] if d < up)


def _sign(x): return int(x % 360 // 30) + 1
def _hd(a, b): return (b - a) % 12 + 1                 # house of sign b counted from sign a


# ------------------------------------------------------------------------------------------------ the year chart
def solar_return(natal, year):
    sun0 = natal["planets"]["Sun"]["lon"]; b = natal["input"]["local"].astimezone(dt.timezone.utc)
    lo = b.replace(year=year) - dt.timedelta(days=3); hi = lo + dt.timedelta(days=6)
    f = lambda x: ((E.body("Sun", E.julday(x))[0] - sun0 + 180) % 360) - 180
    for _ in range(45):
        mid = lo + (hi - lo) / 2
        if f(mid) < 0: lo = mid
        else: hi = mid
    return lo


def year_chart(natal, year):
    t = solar_return(natal, year)
    i = natal["input"]; jd = E.julday(t)
    pos = E.positions(jd, i["lat"], i["lon"])
    P = {p: {"lon": pos[p]["lon"], "speed": pos[p]["speed"], "sign": _sign(pos[p]["lon"]), "deg": pos[p]["lon"] % 30}
         for p in SEVEN + ["Rahu", "Ketu"]}
    lag = pos["Lagna"]["lon"]
    rise, sset = E.sun_times(jd, i["lat"], i["lon"])
    day = rise <= jd <= sset
    local = t.astimezone(ZoneInfo(i["tz"]))
    return {"year": year, "moment": local, "jd": jd, "lagna": lag, "lagna_sign": _sign(lag), "planets": P, "day": day}


def muntha(natal, year):
    done = year - natal["input"]["local"].year
    s = (natal["lagna"]["rashi"] - 1 + done) % 12 + 1
    return s


# --------------------------------------------------------------------------------------------------- strength
def _rel(planet, sign):
    p = RAS["planets"][planet]; lord = RASHI_LORD[sign - 1]
    if sign in p["own"] or lord == planet: return "own"
    if lord in p["friends"]: return "friend"
    if lord in p["enemies"]: return "enemy"
    return "neutral"


def panchavargeeya(planet, lon):
    k = {"own": 30, "friend": 15, "neutral": 15, "enemy": 7.5}[_rel(planet, _sign(lon))]
    debil = (DEEP_EXALT[planet] + 180) % 360
    u = 20 * (abs((lon - debil + 180) % 360 - 180)) / 180
    hl = hadda_lord(lon)
    hrel = "own" if hl == planet else ("friend" if hl in RAS["planets"][planet]["friends"] else "enemy" if hl in RAS["planets"][planet]["enemies"] else "neutral")
    h = {"own": 15, "friend": 7.5, "neutral": 7.5, "enemy": 3.75}[hrel]
    d3 = {"own": 10, "friend": 5, "neutral": 5, "enemy": 2.5}[_rel(planet, varga_rashi(lon, 3))]
    d9 = {"own": 5, "friend": 2.5, "neutral": 2.5, "enemy": 1.25}[_rel(planet, varga_rashi(lon, 9))]
    return round((k + u + h + d3 + d9) / 4, 2)


def harsha(yc, planet):
    s = yc["planets"][planet]["sign"]; h = _hd(yc["lagna_sign"], s); pts = 0
    if HARSHA_HOUSE[planet] == h: pts += 5
    p = RAS["planets"][planet]
    if s == p["exalt"]["rashi"] or s in p["own"]: pts += 5
    if (planet in FEMININE and h in (1, 2, 3, 7, 8, 9)) or (planet not in FEMININE and h in (4, 5, 6, 10, 11, 12)): pts += 5
    if (yc["day"] and planet not in FEMININE) or (not yc["day"] and planet in FEMININE): pts += 5
    return pts


# ---------------------------------------------------------------------------------------------- year lord
def year_lord(natal, yc):
    mun = muntha(natal, yc["year"])
    ls = yc["lagna_sign"]
    c1 = RASHI_LORD[yc["planets"]["Sun" if yc["day"] else "Moon"]["sign"] - 1]
    cands = [(c1, "lord of the sign of the " + ("Sun (day year)" if yc["day"] else "Moon (night year)")),
             (RASHI_LORD[natal["lagna"]["rashi"] - 1], "lord of the birth lagna"),
             (RASHI_LORD[mun - 1], "lord of Muntha"),
             (RASHI_LORD[ls - 1], "lord of the year's lagna"),
             (TRIRAASI[ls][0 if yc["day"] else 1], "Triraasi lord of the year's lagna")]
    rows = []
    for p, why in cands:
        h = _hd(yc["planets"][p]["sign"], ls)           # lagna counted from the planet = the planet's aspect on it
        a = ASPECT.get(h, ("none", "none"))
        rows.append({"planet": p, "why": why, "aspect_on_lagna": a[0], "kind": a[1],
                     "pvb": panchavargeeya(p, yc["planets"][p]["lon"])})
    names = [r["planet"] for r in rows]
    def pick(rs):
        return max(rs, key=lambda r: (r["pvb"], names.count(r["planet"])))["planet"]
    ben = [r for r in rows if "benefic" in r["kind"]]
    mal = [r for r in rows if "malefic" in r["kind"]]
    if ben: lord, how = pick(ben), "strongest candidate with a benefic aspect on the lagna"
    elif mal: lord, how = pick(mal), "no benefic aspect: strongest with a malefic aspect"
    else: lord, how = (pick(rows), "no aspect on the lagna: strongest candidate")
    return lord, how, rows


# ------------------------------------------------------------------------------------------------------ yogas
def _orb(a, b): return (ORB.get(a, 9) + ORB.get(b, 9)) / 2


def _tajika_aspect(yc, a, b):
    return _hd(yc["planets"][a]["sign"], yc["planets"][b]["sign"]) in ASPECT


def ithasala(yc, a, b):
    """'ithasala' (applying) when the faster planet has fewer degrees in its sign and the gap is within the orbs;
    'eesarpha' (separating) when the faster is ahead. Sign relation must be a Tajika aspect."""
    if a == b or not _tajika_aspect(yc, a, b): return None
    f, s = (a, b) if SPEED_RANK[a] > SPEED_RANK[b] else (b, a)
    df, ds = yc["planets"][f]["deg"], yc["planets"][s]["deg"]
    if abs(ds - df) > _orb(f, s): return None
    f_retro = yc["planets"][f]["speed"] < 0 and f not in ("Rahu", "Ketu")
    if df < ds: return None if f_retro else "ithasala"           # PVR pp. 388-389 (a): a retrograde faster planet behind fails
    return "ithasala" if f_retro else "eesarpha"                  # (c): retrograde faster planet ahead converges


def yogas(yc):
    out = []; P = yc["planets"]; ls = yc["lagna_sign"]
    houses = [_hd(ls, P[p]["sign"]) for p in SEVEN]
    if all(h in (1, 4, 7, 10, 2, 5, 8, 11) for h in houses): out.append(("Ishkavala", "all planets in kendras and panaparas - wealth"))
    if all(h in (3, 6, 9, 12) for h in houses): out.append(("Induvara", "all planets in apoklimas - disappointment"))
    pairs = {}
    for i, a in enumerate(SEVEN):
        for b in SEVEN[i + 1:]:
            k = ithasala(yc, a, b)
            if k: pairs[(a, b)] = k
    for (a, b), k in pairs.items():
        weak = [p for p in (a, b) if RAS["planets"][p]["debil"]["rashi"] == P[p]["sign"] or P[p]["speed"] < 0]
        if k == "ithasala":
            out.append(("Ithasala", f"{a} and {b} applying - what they rule comes together"))
            if weak: out.append(("Radda", f"{a}-{b} ithasala spoiled by {', '.join(weak)} (debilitated or retrograde)"))
            if "Moon" not in (a, b) and any(ithasala(yc, "Moon", x) == "ithasala" for x in (a, b)):
                out.append(("Kamboola", f"the Moon joins the {a}-{b} ithasala - strengthens it"))
        else:
            out.append(("Eesarpha", f"{a} and {b} separating - a matter passing away"))
    for i, a in enumerate(SEVEN):
        for b in SEVEN[i + 1:]:
            if (a, b) in pairs or not _tajika_aspect(yc, a, b) is False and False: continue
            if (a, b) in pairs: continue
            for c in SEVEN:
                if c in (a, b): continue
                if ithasala(yc, c, a) == "ithasala" and ithasala(yc, c, b) == "ithasala":
                    if SPEED_RANK[c] > max(SPEED_RANK[a], SPEED_RANK[b]): out.append(("Nakta", f"{c} carries the matter between {a} and {b}"))
                    elif SPEED_RANK[c] < min(SPEED_RANK[a], SPEED_RANK[b]): out.append(("Yamaya", f"{c} (slower) joins {a} and {b}"))
    out += yogas_more(yc, pairs)
    return out


def _strong(yc, p):
    s = yc["planets"][p]["sign"]; d = RAS["planets"][p]
    return s == d["exalt"]["rashi"] or s in d["own"] or panchavargeeya(p, yc["planets"][p]["lon"]) >= 10


def yogas_more(yc, pairs):
    """PVR ch. 29 pp. 391-394: Manahoo, Gairi-kamboola, Khallasara, Duhphali-kutta, Duttota, Thambira, Kutta, Durupha."""
    out = []; P = yc["planets"]; ls = yc["lagna_sign"]; lag_lord = RASHI_LORD[ls - 1]
    for (a, b), k in pairs.items():
        if k != "ithasala": continue
        f, sl = (a, b) if SPEED_RANK[a] > SPEED_RANK[b] else (b, a)
        for m in ("Saturn", "Mars"):
            if m not in (a, b) and P[m]["sign"] == P[f]["sign"] and abs(P[m]["deg"] - P[f]["deg"]) <= ORB[f]:
                out.append(("Manahoo", f"{m} sits with {f} within its orb - the {a}-{b} ithasala is spoiled"))
        if _strong(yc, f) and not _strong(yc, sl): out.append(("Duhphali-kutta", f"{f} strong, {sl} weak in the {a}-{b} ithasala - ambitions realised"))
        if not _strong(yc, a) and not _strong(yc, b):
            helpers = [c for c in SEVEN if c not in (a, b) and _strong(yc, c) and any(ithasala(yc, c, x) == "ithasala" for x in (a, b))]
            if helpers: out.append(("Duttota", f"{a} and {b} both weak, helped by an ithasala with strong {helpers[0]} - good"))
        bad = lambda p: _hd(ls, P[p]["sign"]) in (6, 8, 12) and (P[p]["speed"] < 0 or RAS["planets"][p]["debil"]["rashi"] == P[p]["sign"])
        if bad(a) and bad(b): out.append(("Durupha", f"{a}-{b} ithasala between afflicted planets in 6/8/12 - powerless"))
    mo = P["Moon"]
    if mo["deg"] >= 29:
        nxt = mo["sign"] % 12 + 1
        d = RAS["planets"]["Moon"]
        if mo["sign"] not in (d["exalt"]["rashi"], d["debil"]["rashi"]):
            for c in SEVEN:
                if c != "Moon" and _strong(yc, c) and _hd(nxt, P[c]["sign"]) in ASPECT:
                    out.append(("Gairi-kamboola", f"Moon at the end of its sign will join strong {c} - realised after delay")); break
    for p in SEVEN:
        if P[p]["deg"] >= 29:
            nxt = P[p]["sign"] % 12 + 1
            for c in SEVEN:
                if c != p and SPEED_RANK[c] < SPEED_RANK[p] and _hd(nxt, P[c]["sign"]) in ASPECT:
                    out.append(("Thambira", f"{p} at the end of its sign meets {c} after moving on - after delay and effort")); break
    for x in SEVEN:
        if x in ("Moon", lag_lord): continue
        lo, hi = sorted((P["Moon"]["lon"], P[x]["lon"]))
        if lo < P[lag_lord]["lon"] < hi and not ithasala(yc, lag_lord, "Moon") and not ithasala(yc, lag_lord, x) and hi - lo < 30:
            out.append(("Khallasara", f"the lagna lord {lag_lord} lies between the Moon and {x} - what {x} rules is weakened"))
    for p in SEVEN:
        if P[p]["sign"] == ls:
            for c in SEVEN:
                if c != p and _hd(ls, P[c]["sign"]) in (1, 4, 7, 10, 2, 5, 8, 11) and _strong(yc, c) and _hd(P[c]["sign"], ls) in ASPECT:
                    out.append(("Kutta", f"{p} in the lagna seen by strong {c} - desires fulfilled (scholars differ, PVR fn 84)")); break
    return out


# ------------------------------------------------------------------------------------------------------ sahams
def sahams(natal, yc):
    P = {p: yc["planets"][p]["lon"] for p in SEVEN}; L = yc["lagna"]; ls = yc["lagna_sign"]
    cusp = lambda h: (L + (h - 1) * 30) % 360                       # equal houses from the lagna degree - our convention
    lord_lon = lambda h: P[RASHI_LORD[(ls - 1 + h - 1) % 12]] if RASHI_LORD[(ls - 1 + h - 1) % 12] in P else 0
    lagna_lord = RASHI_LORD[ls - 1]
    def f(a, b, c):
        r = (a - b + c) % 360
        if not ((c - b) % 360 < (a - b) % 360): r = (r + 30) % 360
        return r
    S = {}
    def add(name, a, b, c, rev=True):
        if not yc["day"] and rev and name not in NO_REVERSE: a, b = b, a
        S[name] = f(a, b, c)
    add("Punya", P["Moon"], P["Sun"], L)
    add("Vidya", P["Sun"], P["Moon"], L)
    pun = S["Punya"]
    add("Yasas", P["Jupiter"], pun, L); add("Mitra", P["Jupiter"], pun, P["Venus"]); add("Mahatmya", pun, P["Mars"], L)
    add("Asha", P["Saturn"], P["Mars"], L)
    if lagna_lord == "Mars": add("Samartha", P["Jupiter"], P["Mars"], L)
    else: add("Samartha", P["Mars"], P[lagna_lord], L)
    add("Bhratri", P["Jupiter"], P["Saturn"], L); add("Gaurava", P["Jupiter"], P["Moon"], P["Sun"])
    add("Pitri", P["Saturn"], P["Sun"], L); add("Rajya", P["Saturn"], P["Sun"], L); add("Matri", P["Moon"], P["Venus"], L)
    add("Putra", P["Jupiter"], P["Moon"], L); add("Jeeva", P["Saturn"], P["Jupiter"], L); add("Karma", P["Mars"], P["Mercury"], L)
    add("Roga", L, P["Moon"], L); add("Kali", P["Jupiter"], P["Mars"], L); add("Sastra", P["Jupiter"], P["Saturn"], P["Mercury"])
    add("Bandhu", P["Mercury"], P["Moon"], L); add("Mrityu", cusp(8), P["Moon"], L)
    add("Paradesa", cusp(9), lord_lon(9), L); add("Artha", cusp(2), lord_lon(2), L); add("Paradara", P["Venus"], P["Sun"], L)
    add("Vanik", P["Moon"], P["Mercury"], L)
    if yc["day"]: S["Karyasiddhi"] = f(P["Saturn"], P["Sun"], P[RASHI_LORD[_sign(P["Sun"]) - 1]])
    else: S["Karyasiddhi"] = f(P["Saturn"], P["Moon"], P[RASHI_LORD[_sign(P["Moon"]) - 1]])
    add("Vivaha", P["Venus"], P["Saturn"], L); add("Santapa", P["Saturn"], P["Moon"], cusp(6)); add("Sraddha", P["Venus"], P["Mars"], L)
    add("Preeti", S["Sastra"], pun, L); add("Jadya", P["Mars"], P["Saturn"], P["Mercury"]); add("Vyapara", P["Mars"], P["Saturn"], L)
    add("Satru", P["Mars"], P["Saturn"], L); add("Jalapatana", 105.0, P["Saturn"], L); add("Bandhana", pun, P["Saturn"], L)
    add("Apamrityu", cusp(8), P["Mars"], L); add("Labha", cusp(11), lord_lon(11), L)
    out = {}
    for k, v in S.items():
        s = _sign(v)
        out[k] = {"lon": round(v, 2), "sign_name": RASHI_NAMES[s - 1], "house": _hd(ls, s), "lord": RASHI_LORD[s - 1],
                  "never_spoken": k in NEVER_SPOKEN}
    return out


# ------------------------------------------------------------------------------------------------------ dashas
def mudda(natal, yc):
    done = yc["year"] - natal["input"]["local"].year
    star, _, frac = nakshatra_of(natal["planets"]["Moon"]["lon"])
    lord = NAK_LIST[star - 1]["lord"]
    n = (MUDDA_NUM[lord] + done) % 9 or 9
    idx = n - 1; t = yc["moment"]; out = []
    for j in range(9):
        p, d = MUDDA_DAYS[(idx + j) % 9]
        days = d * (1 - frac) if j == 0 else d
        out.append({"lord": p, "from": t, "to": t + dt.timedelta(days=days)}); t = out[-1]["to"]
    p, d = MUDDA_DAYS[idx]                                  # the first lord's unused part closes the year
    if frac > 0: out.append({"lord": p, "from": t, "to": t + dt.timedelta(days=d * frac)})
    return out


def patyayini(yc):
    items = [("Lagna", yc["lagna"] % 30)] + [(p, yc["planets"][p]["deg"]) for p in SEVEN]
    items.sort(key=lambda x: x[1])
    total = items[-1][1] or 1; prev = 0; t = yc["moment"]; out = []
    for name, k in items:
        pat = k - prev; prev = k
        days = 365.2425 * pat / total
        if days <= 0: continue
        out.append({"lord": name, "days": round(days, 2), "from": t, "to": t + dt.timedelta(days=days)}); t = out[-1]["to"]
    return out


# ---------------------------------------------------------------------------------------------------- report
def year_report(natal, year):
    yc = year_chart(natal, year); mun = muntha(natal, year)
    lord, how, rows = year_lord(natal, yc)
    return {"year": year, "chart": yc, "muntha": mun, "muntha_house_from_year_lagna": _hd(yc["lagna_sign"], mun),
            "muntha_house_from_birth_lagna": _hd(natal["lagna"]["rashi"], mun),
            "year_lord": lord, "year_lord_how": how, "candidates": rows, "yogas": yogas(yc),
            "harsha": {p: harsha(yc, p) for p in SEVEN}, "pvb": {p: panchavargeeya(p, yc["planets"][p]["lon"]) for p in SEVEN},
            "sahams": sahams(natal, yc), "mudda": mudda(natal, yc), "patyayini": patyayini(yc)}


KEY_SAHAMS = ["Punya", "Vidya", "Yasas", "Rajya", "Karma", "Artha", "Vanik", "Vyapara", "Karyasiddhi", "Vivaha",
              "Labha", "Paradesa", "Bandhu", "Mitra", "Satru"]


def markdown(natal, year):
    r = year_report(natal, year); yc = r["chart"]; f = lambda x: x.strftime("%d %b %Y")
    L = [f"\n## 18. Annual chart (Tajika) for the year beginning {yc['moment'].strftime('%d %b %Y %H:%M')} (built 7 Dec 2026; PVR ch. 27-30; untested)\n",
         f"Year's lagna {RASHI_NAMES[yc['lagna_sign'] - 1]} ({'day' if yc['day'] else 'night'} year). "
         f"Muntha in {RASHI_NAMES[r['muntha'] - 1]}: house {r['muntha_house_from_year_lagna']} of the year's chart "
         f"({MUNTHA_EFFECT.get(r['muntha_house_from_year_lagna'], '')}), house {r['muntha_house_from_birth_lagna']} from the birth lagna.  ",
         f"Year lord: **{r['year_lord']}** - {r['year_lord_how']}.\n",
         "| Candidate | Why | Aspect on the year's lagna | Panchavargeeya |", "|---|---|---|---|"]
    for c in r["candidates"]:
        L.append(f"| {c['planet']} | {c['why']} | {c['aspect_on_lagna']} ({c['kind']}) | {c['pvb']} |")
    L += ["", "| Planet | Sign | House | Harsha (0-20) | Panchavargeeya |", "|---|---|---|---|---|"]
    for p in SEVEN:
        s = yc["planets"][p]["sign"]
        L.append(f"| {p} | {RASHI_NAMES[s - 1]} | {_hd(yc['lagna_sign'], s)} | {r['harsha'][p]} | {r['pvb'][p]} |")
    L += ["", "Tajika yogas: " + ("; ".join(f"**{n}** - {t}" for n, t in r["yogas"]) or "none") + "\n",
          "| Saham | Sign | House in year chart | Lord |", "|---|---|---|---|"]
    for k in KEY_SAHAMS:
        s = r["sahams"][k]; L.append(f"| {k} | {s['sign_name']} | {s['house']} | {s['lord']} |")
    L += ["", "Mudda dasha: " + "; ".join(f"{x['lord']} {f(x['from'])}-{f(x['to'])}" for x in r["mudda"]),
          "", "- Panchavargeeya includes the Hadda part (PVR Table 72, extracted 7 Dec 2026); neutral signs are scored as friends - our convention.",
          "- Saham houses use equal houses from the year's lagna degree - our convention. Death and illness sahams are computed but never spoken.",
          "- Nothing in this section has been tested by us; Tajika Neelakanthi has not been read."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("date"); ap.add_argument("time"); ap.add_argument("lat", type=float)
    ap.add_argument("lon", type=float); ap.add_argument("tz"); ap.add_argument("--year", type=int, default=dt.date.today().year)
    a = ap.parse_args(argv)
    print(markdown(build_chart(a.date, a.time, a.lat, a.lon, a.tz), a.year))


if __name__ == "__main__":
    main()
