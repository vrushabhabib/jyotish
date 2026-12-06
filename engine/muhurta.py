"""Muhurta - choosing a good time for an undertaking. Built 7 Dec 2026.

    python3 -m engine.muhurta ACTIVITY FROM TO --place LAT LON TZ [--birth DATE TIME LAT LON TZ] [--partner DATE TIME LAT LON TZ] [--top 10]
    python3 -m engine.muhurta panchanga DATE TIME --place LAT LON TZ
    ACTIVITY: wedding | business | travel | house_entry | house_construction | property | vehicle | education | naming | general

Sources (kb/sources/added-2026-12-07.md): Varahamihira's Vivahapatala (VP), Yogayatra (BY) and Brihat Samhita (BS) from
GRETIL; P.V.R. Narasimha Rao ch. 36 Table 79 (PVR); Jataka Parijata 1.57 (Moon's danger degrees); popular Rahu kalam (WEB).
Every candidate window prints the rules it passed and the cautions it carries, each with its source.
Nothing here is tested: a muhurta can only be judged against an outcome, so chosen times should be logged in the ledger
(kind 'muhurta') with what was undertaken, and scored later.
"""
from __future__ import annotations
import argparse, datetime as dt
from zoneinfo import ZoneInfo
from engine import ephemeris as E
from engine.chart import RASHI_NAMES, RASHI_LORD, NAK_LIST, build_chart

STAR = {n["name"]: i + 1 for i, n in enumerate(NAK_LIST)}
WEEKDAY = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
TITHI = ["Pratipat", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashti", "Saptami", "Ashtami", "Navami", "Dashami",
         "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima"]
YOGA = ["Vishkambha", "Preeti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda",
        "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
        "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti"]
KARANA7 = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti"]
HORA_ORDER = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]
DAY_LORD = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
RAHU_KALAM = {0: (8, 5, 7), 1: (2, 4, 6), 2: (7, 3, 5), 3: (5, 2, 4), 4: (6, 1, 3), 5: (4, 7, 2), 6: (3, 6, 1)}  # Rahu, Yamaganda, Gulika
MOON_DANGER = {1: 8, 2: 25, 3: 22, 4: 22, 5: 21, 6: 1, 7: 4, 8: 23, 9: 18, 10: 20, 11: 20, 12: 10}       # Jataka Parijata 1.57
MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
BENEFIC = {"Jupiter", "Venus", "Mercury", "Moon"}
BENEFIC_SIGNS = {2, 3, 4, 6, 7, 9, 12}            # signs owned by Venus, Mercury, Moon, Jupiter
S = lambda *names: {STAR[n] for n in names}
LIST_A = S("Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Anuradha",
           "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Uttara Bhadrapada", "Revati")
LIST_B = S("Rohini", "Mrigashira", "Uttara Phalguni", "Chitra", "Anuradha", "Uttara Ashadha", "Dhanishta", "Shatabhisha",
           "Uttara Bhadrapada", "Revati")
LIST_C = LIST_A | S("Pushya")
FIXED_STARS = S("Rohini", "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada")            # BS 97.6
LIGHT_STARS = S("Hasta", "Ashwini", "Pushya")                                                  # BS 97.9
SOFT_STARS = S("Anuradha", "Chitra", "Revati", "Mrigashira")                                   # BS 97.10

ACT = {
    "wedding": dict(stars=S("Rohini", "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada", "Revati", "Mrigashira",
                            "Mula", "Anuradha", "Magha", "Hasta", "Swati"), stars_src="BS 99.07 (VP_19 in part)",
                    days={1, 3, 4, 5}, days_src="VP_74 (Wed, Thu, Fri; PVR adds Monday)", day_note={1: "Monday: PVR only - VP_74 calls it inauspicious"},
                    tithis={2, 3, 5, 7, 10, 11, 12, 13, 15}, tithi_src="PVR Table 79", lagnas=BENEFIC_SIGNS, lagna_src="PVR: benefic-owned lagna",
                    empty=(7, 8), empty_src="PVR: 7th clean; 8th empty (general)", moon_alone=True, karana_bonus={"Taitila"},
                    bright_pref=True),
    "business": dict(stars=FIXED_STARS | LIGHT_STARS | SOFT_STARS, stars_src="BS 97.6, 97.9, 97.10 (fixed for lasting acts, light for trade, soft for agreements)",
                     days={1, 3, 4, 5}, days_src="BY 5.1-5.4 by analogy (Wed good, Fri pleasant; Sun, Tue, Sat trouble) - extension ours",
                     tithis={2, 3, 5, 7, 10, 11, 12, 13, 15}, tithi_src="PVR Table 79 common set", lagnas=None, lagna_src="",
                     empty=(8,), empty_src="PVR: 8th empty", karana_bonus={"Vanija"}, strong_houses=(10, 11),
                     strong_src="PVR p.475: lagna, 6th and 10th strong for work; 11th for gains - ours"),
    "travel": dict(stars=S("Pushya", "Hasta", "Ashwini", "Anuradha", "Mrigashira", "Revati", "Shravana", "Dhanishta",
                           "Rohini", "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada"), stars_src="BY 4.5-4.6",
                   avoid_stars=S("Ardra", "Purva Bhadrapada", "Bharani", "Swati", "Krittika", "Magha", "Mula", "Vishakha"),
                   days={3, 4, 5}, days_src="BY 5.1-5.4 (Wed good, Fri pleasant; Thursday not stated - allowed, ours)",
                   tithis={1, 2, 3, 5, 7, 10, 11, 13, 15} - {6, 8, 12}, tithi_src="BY 3.1-3.2 (6, 8, 12 and rikta bad)",
                   lagnas=set(range(1, 13)) - {2, 8, 4, 12}, lagna_src="BY 8.5, 8.19 (not Taurus, Scorpio, Cancer, Pisces)",
                   empty=(8,), empty_src="BY 8.8-12 (8th harmful)", avoid_karana={"Gara", "Vanija", "Vishti"},
                   moon_not_birth_sign=True, abhijit_bonus=True),
    "house_entry": dict(stars=LIST_B, stars_src="PVR Table 79 list B", days={1, 3, 4, 5}, days_src="PVR Table 79",
                        tithis={2, 3, 5, 7, 10, 11, 13, 15}, tithi_src="PVR Table 79", lagnas={2, 3, 5, 6, 8, 9, 11, 12},
                        lagna_src="PVR Table 79", empty=(8,), empty_src="PVR Table 79", strong_houses=(4,), strong_src="PVR: 4th strong"),
    "house_construction": dict(stars=LIST_A, stars_src="PVR Table 79 list A", days={1, 3, 4, 5}, days_src="PVR Table 79",
                               tithis={2, 3, 5, 7, 11, 13, 15}, tithi_src="PVR Table 79", lagnas={2, 3, 6, 9, 11, 12, 5, 8},
                               lagna_src="PVR Table 79", empty=(8,), empty_src="PVR Table 79", karana_bonus={"Gara"}),
    "property": dict(stars=LIST_B | FIXED_STARS, stars_src="PVR list B + BS 97.6 fixed stars", days={1, 3, 4, 5},
                     days_src="PVR Table 79 (house) - ours for purchase", tithis={2, 3, 5, 7, 10, 11, 13, 15}, tithi_src="PVR Table 79",
                     lagnas={2, 5, 8, 11, 3, 6, 9, 12}, lagna_src="fixed or dual lagna - ours", empty=(8,), empty_src="PVR",
                     strong_houses=(4,), strong_src="PVR p.475: 1st and 4th strong for real estate"),
    "vehicle": dict(stars=LIST_C, stars_src="PVR list C - ours for vehicles", days={1, 3, 4, 5}, days_src="PVR common set",
                    tithis={2, 3, 5, 7, 10, 11, 13, 15}, tithi_src="PVR common set", lagnas=BENEFIC_SIGNS, lagna_src="benefic lagna - ours",
                    empty=(8,), empty_src="PVR", strong_houses=(4,), strong_src="PVR p.475: 1st and 4th strong"),
    "education": dict(stars=S("Ashwini", "Punarvasu", "Hasta", "Chitra", "Swati", "Anuradha", "Shravana", "Revati",
                              "Mrigashira", "Ardra", "Dhanishta", "Shatabhisha"), stars_src="PVR Table 79 (teaching letters)",
                      days={1, 3, 4, 5}, days_src="PVR Table 79", tithis={2, 3, 5, 7, 10, 11, 12}, tithi_src="PVR Table 79",
                      lagnas={3, 6, 9, 12}, lagna_src="PVR Table 79", empty=(8,), empty_src="PVR Table 79"),
    "naming": dict(stars=LIST_C, stars_src="PVR Table 79 list C", days={0, 1, 3, 4, 6}, days_src="PVR Table 79",
                   tithis={2, 3, 5, 7, 10, 11, 13}, tithi_src="PVR Table 79", lagnas=BENEFIC_SIGNS, lagna_src="PVR: benefic lagna",
                   empty=(8,), empty_src="PVR Table 79"),
    "general": dict(stars=LIST_C, stars_src="PVR list C", days={1, 3, 4, 5}, days_src="PVR common set",
                    tithis={2, 3, 5, 7, 10, 11, 12, 13, 15}, tithi_src="PVR common set", lagnas=BENEFIC_SIGNS,
                    lagna_src="PVR: benefic lagna", empty=(8,), empty_src="PVR"),
}


# ---------------------------------------------------------------------------------------------- panchanga
def _sun_day(jd, lat, lon):
    rise, sset = E.sun_times(jd, lat, lon)
    if jd < rise:
        rise, sset = E.sun_times(jd - 1.0, lat, lon)
    return rise, sset


def _dt(jd):
    d = E.jd_to_datetime(jd)
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def panchanga(when: dt.datetime, lat, lon):
    jd = E.julday(when.astimezone(dt.timezone.utc))
    pos = E.positions(jd, lat, lon)
    sun, moon = pos["Sun"]["lon"], pos["Moon"]["lon"]
    el = (moon - sun) % 360
    t = int(el // 12) + 1
    k = int(el // 6)
    karana = ("Kimstughna" if k == 0 else KARANA7[(k - 1) % 7] if k <= 56 else ["Shakuni", "Chatushpada", "Naga"][k - 57])
    yoga = int(((sun + moon) % 360) // (360 / 27)) + 1
    star = int(moon // (360 / 27)) + 1
    rise, sset = _sun_day(jd, lat, lon)
    vd = (_dt(rise).astimezone(when.tzinfo).weekday() + 1) % 7      # Vedic day from sunrise; 0 = Sunday
    daylen = sset - rise
    def seg(n): return (rise + (n - 1) * daylen / 8, rise + n * daylen / 8)
    rk, yg, gk = (seg(n) for n in RAHU_KALAM[vd])
    hora_i = int((jd - rise) * 24) % 24
    hora = HORA_ORDER[(HORA_ORDER.index(DAY_LORD[vd]) + hora_i) % 7]
    mid = rise + daylen / 2
    abhijit = (mid - daylen / 30, mid + daylen / 30)                               # 8th of 15 day-muhurtas, centred on noon
    asc = pos["Lagna"]["lon"]
    return {"jd": jd, "pos": pos, "tithi": t, "tithi_name": ("Shukla " if t <= 15 else "Krishna ") + (TITHI[(t - 1) % 15] if t != 30 else "Amavasya"),
            "paksha": "bright" if t <= 15 else "dark", "tithi_in_paksha": (t - 1) % 15 + 1, "karana": karana,
            "yoga": yoga, "yoga_name": YOGA[yoga - 1], "star": star, "star_name": NAK_LIST[star - 1]["name"],
            "moon_sign": int(moon // 30) + 1, "moon_deg": moon % 30, "sun_sign": int(sun // 30) + 1,
            "weekday": vd, "weekday_name": WEEKDAY[vd], "sunrise": rise, "sunset": sset,
            "rahu_kalam": rk, "yamaganda": yg, "gulika": gk, "hora": hora, "abhijit": abhijit,
            "lagna_sign": int(asc // 30) + 1, "lagna_deg": asc % 30, "is_day": rise <= jd <= sset}


def _house(lag_sign, sign): return (sign - lag_sign) % 12 + 1


def tara(birth_star, star):
    n = (star - birth_star) % 27 + 1; t = n % 9 or 9
    names = {1: "Janma", 2: "Sampat", 3: "Vipat", 4: "Kshema", 5: "Pratyak", 6: "Sadhana", 7: "Naidhana", 8: "Mitra", 9: "Parama Mitra"}
    return t, names[t], t not in (3, 5, 7)


# --------------------------------------------------------------------------------------------- one moment
def judge(activity, p, persons=()):
    """Returns (ok, score, passed[], problems[], cautions[]). persons = [(label, natal chart)]."""
    a = ACT[activity]; ok = True; score = 0; good, bad, warn = [], [], []
    tp = p["tithi_in_paksha"]
    # rules for every activity
    if p["karana"] == "Vishti": ok = False; bad.append("Vishti karana - nothing auspicious (BS 99.04)")
    if p["yoga"] in (17, 27): ok = False; bad.append(f"{p['yoga_name']} yoga (BS 99.08; BY 12.1)")
    if tp in (4, 9, 14): ok = False; bad.append("rikta tithi (VP_17; BS 99.08)")
    if p["tithi"] == 30: ok = False; bad.append("new moon (Amavasya)")
    if abs(p["moon_deg"] - MOON_DANGER[p["moon_sign"]]) < 1: ok = False; bad.append("Moon on its danger degree (Jataka Parijata 1.57)")
    lag = p["lagna_sign"]; P = p["pos"]
    in_lag = [q for q in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if int(P[q]["lon"] // 30) + 1 == lag]
    mal_lag = [q for q in in_lag if q in MALEFIC]
    if mal_lag: ok = False; bad.append(f"malefic in the lagna: {', '.join(mal_lag)} (BY 8.13-14, 11.6)")
    ben_lag = [q for q in in_lag if q in BENEFIC]
    if ben_lag: score += 2; good.append(f"benefic in the lagna: {', '.join(ben_lag)} (BY 11.6)")
    # activity rules
    if p["star"] in a["stars"]: score += 2; good.append(f"star {p['star_name']} ({a['stars_src']})")
    else: ok = False; bad.append(f"star {p['star_name']} not in the list ({a['stars_src']})")
    if p["star"] in a.get("avoid_stars", set()): ok = False; bad.append(f"star {p['star_name']} among the worst for this (BY 4.5)")
    if p["weekday"] in a["days"]:
        score += 1; good.append(f"{p['weekday_name']} ({a['days_src']})")
        if p["weekday"] in a.get("day_note", {}): warn.append(a["day_note"][p["weekday"]])
    else: ok = False; bad.append(f"{p['weekday_name']} not suitable ({a['days_src']})")
    if tp in a["tithis"]: score += 1; good.append(f"{p['tithi_name']} ({a['tithi_src']})")
    else: ok = False; bad.append(f"{p['tithi_name']} not in the list ({a['tithi_src']})")
    if a.get("lagnas") is not None:
        if lag in a["lagnas"]: score += 1; good.append(f"{RASHI_NAMES[lag - 1]} rising ({a['lagna_src']})")
        else: ok = False; bad.append(f"{RASHI_NAMES[lag - 1]} rising not suitable ({a['lagna_src']})")
    for h in a.get("empty", ()):
        occ = [q for q in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
               if _house(lag, int(P[q]["lon"] // 30) + 1) == h]
        if occ: ok = False; bad.append(f"house {h} occupied by {', '.join(occ)} ({a['empty_src']})")
    for h in a.get("strong_houses", ()):
        ben = [q for q in ("Jupiter", "Venus", "Mercury") if _house(lag, int(P[q]["lon"] // 30) + 1) == h]
        if ben: score += 1; good.append(f"benefic in house {h}: {', '.join(ben)} ({a['strong_src']})")
    if p["karana"] in a.get("karana_bonus", set()): score += 1; good.append(f"{p['karana']} karana (BS 99.3-4)")
    if p["karana"] in a.get("avoid_karana", set()): ok = False; bad.append(f"{p['karana']} karana excluded (BY 6.1)")
    if a.get("moon_alone"):
        mj = [q for q in ("Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu") if int(P[q]["lon"] // 30) + 1 == p["moon_sign"]]
        if mj: ok = False; bad.append(f"Moon joined by {', '.join(mj)} (VP_54)")
    if a.get("bright_pref"):
        if p["paksha"] == "bright": score += 1; good.append("bright fortnight (VP_17)")
        else: warn.append("dark fortnight - VP_17 prefers the bright")
    if activity == "wedding":
        if p["sun_sign"] in (4, 5, 6, 7, 8, 9): warn.append("Sun in its southern course - VP_74 avoids it")
        if p["sun_sign"] == 12: warn.append("about the month of Chaitra - VP_16, 74 avoid it (month taken from the Sun's sign - ours)")
        if p["sun_sign"] == 9: warn.append("about the month of Pausha - VP_74 avoids it (from the Sun's sign - ours)")
    if a.get("abhijit_bonus") and p["abhijit"][0] <= p["jd"] <= p["abhijit"][1]: score += 2; good.append("Abhijit muhurta at midday (BY 6.7)")
    if p["rahu_kalam"][0] <= p["jd"] <= p["rahu_kalam"][1]: ok = False; bad.append("Rahu kalam (popular practice - WEB)")
    if p["yamaganda"][0] <= p["jd"] <= p["yamaganda"][1]: warn.append("Yamaganda (popular practice)")
    # person-specific
    for label, natal in persons:
        bs = int(natal["planets"]["Moon"]["lon"] // (360 / 27)) + 1
        t, tn, tok = tara(bs, p["star"])
        if t == 1: warn.append(f"{label}: Janma tara (the birth star itself) - not named good or bad in BY 4.14-18")
        elif tok: score += 1; good.append(f"{label}: {tn} tara (BY 4.14-18)")
        else: ok = False; bad.append(f"{label}: {tn} tara - bad (BY 4.14-18)")
        mh = _house(natal["planets"]["Moon"]["rashi"], p["moon_sign"])
        if mh in (1, 3, 6, 7, 10, 11):
            if activity == "travel" and mh == 1: ok = False; bad.append(f"{label}: Moon in the birth sign (BY 7.1)")
            elif mh in (1, 7) and activity != "wedding": warn.append(f"{label}: Moon in house {mh} from the birth Moon - good for a wedding (VP_21), not an upachaya")
            else: score += 1; good.append(f"{label}: Moon in house {mh} from the birth Moon (VP_21; BY 7.8)")
        else: warn.append(f"{label}: Moon in house {mh} from the birth Moon - not a strong Moon (VP_21; BY 7.8-9)")
    return ok, score, good, bad, warn


def search(activity, start: dt.date, end: dt.date, lat, lon, tz, persons=(), step_min=15, hours=(5, 23)):
    zi = ZoneInfo(tz); rows = []; d = start
    while d <= end:
        t = dt.datetime(d.year, d.month, d.day, hours[0], 0, tzinfo=zi)
        stop = dt.datetime(d.year, d.month, d.day, hours[1], 0, tzinfo=zi)
        while t < stop:
            p = panchanga(t, lat, lon); ok, sc, g, b, w = judge(activity, p, persons)
            if ok: rows.append({"t": t, "score": sc - len(w) * 0.5, "p": p, "good": g, "warn": w})
            t += dt.timedelta(minutes=step_min)
        d += dt.timedelta(days=1)
    wins = []
    for r in rows:                                   # merge consecutive passing steps with the same lagna and star
        if wins and (r["t"] - wins[-1]["to"]) <= dt.timedelta(minutes=step_min) and r["p"]["lagna_sign"] == wins[-1]["p"]["lagna_sign"] \
                and r["p"]["star"] == wins[-1]["p"]["star"]:
            wins[-1]["to"] = r["t"]; continue
        wins.append({"from": r["t"], "to": r["t"], "score": r["score"], "p": r["p"], "good": r["good"], "warn": r["warn"]})
    for w in wins: w["to"] = w["to"] + dt.timedelta(minutes=step_min)
    return sorted(wins, key=lambda w: (-w["score"], w["from"]))


def markdown_windows(activity, wins, top=10):
    L = [f"## Muhurta - {activity.replace('_', ' ')} (built 7 Dec 2026; untested - log the chosen time in the ledger)\n",
         "| # | Date | Time | Rising | Star | Tithi | Score | Why it passes | Cautions |", "|---|---|---|---|---|---|---|---|---|"]
    for i, w in enumerate(wins[:top], 1):
        p = w["p"]
        L.append(f"| {i} | {w['from'].strftime('%d %b %Y')} ({p['weekday_name'][:3]} by sunrise) | {w['from'].strftime('%H:%M')}-{w['to'].strftime('%H:%M')} | "
                 f"{RASHI_NAMES[p['lagna_sign'] - 1]} | {p['star_name']} | {p['tithi_name']} | {w['score']:.1f} | "
                 f"{'; '.join(w['good'])} | {'; '.join(w['warn']) or '-'} |")
    if not wins: L.append("| - | no time in this range passes every rule | | | | | | | |")
    return "\n".join(L)


def markdown_panchanga(p, tz):
    f = lambda j: _dt(j).astimezone(ZoneInfo(tz)).strftime("%H:%M")
    return "\n".join([
        f"Weekday {p['weekday_name']}; tithi {p['tithi_name']}; star {p['star_name']}; yoga {p['yoga_name']}; karana {p['karana']}.",
        f"Sunrise {f(p['sunrise'])}, sunset {f(p['sunset'])}; Rahu kalam {f(p['rahu_kalam'][0])}-{f(p['rahu_kalam'][1])}; "
        f"Yamaganda {f(p['yamaganda'][0])}-{f(p['yamaganda'][1])}; Gulika {f(p['gulika'][0])}-{f(p['gulika'][1])}; "
        f"Abhijit {f(p['abhijit'][0])}-{f(p['abhijit'][1])}; hora of {p['hora']}; {RASHI_NAMES[p['lagna_sign'] - 1]} rising."])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("activity"); ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--place", nargs=3, required=True, metavar=("LAT", "LON", "TZ"))
    ap.add_argument("--birth", nargs=5, metavar=("DATE", "TIME", "LAT", "LON", "TZ"))
    ap.add_argument("--partner", nargs=5, metavar=("DATE", "TIME", "LAT", "LON", "TZ"))
    ap.add_argument("--top", type=int, default=10); ap.add_argument("--step", type=int, default=15)
    x = ap.parse_args(argv)
    lat, lon, tz = float(x.place[0]), float(x.place[1]), x.place[2]
    if x.activity == "panchanga":
        t = dt.datetime.fromisoformat(f"{x.a}T{x.b}").replace(tzinfo=ZoneInfo(tz))
        print(markdown_panchanga(panchanga(t, lat, lon), tz)); return
    persons = []
    for label, b in (("person", x.birth), ("partner", x.partner)):
        if b: persons.append((label, build_chart(b[0], b[1], float(b[2]), float(b[3]), b[4])))
    wins = search(x.activity, dt.date.fromisoformat(x.a), dt.date.fromisoformat(x.b), lat, lon, tz, persons, step_min=x.step)
    print(markdown_windows(x.activity, wins, x.top))


if __name__ == "__main__":
    main()
