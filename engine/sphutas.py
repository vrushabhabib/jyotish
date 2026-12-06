"""Special points and extra divisions found in round 3 of 7 Dec 2026.

    python3 -m engine.sphutas DATE TIME LAT LON TZ

  - Yogi point = Sun + Moon + 93 deg 20 min; Yogi planet = lord of its star; Avayogi point = Yogi point + 186 deg 40 min;
    Avayogi planet = lord of its star; Duplicate Yogi = lord of the sign of the Yogi point. Source: dekhopanchang.com,
    tuningmymelody.blogspot.com (free web; modern practice, lowest authority). The pages disagree on the Duplicate Yogi;
    the sign-of-the-point reading is used and flagged.
  - Pushkara navamsa: by element - fire signs 20-23d20m and 26d40m-30; earth 6d40m-10 and 13d20m-16d40m; air
    16d40m-20 and 23d20m-26d40m; water 0-3d20m and 6d40m-10 (aaps.space and gkayapilla.blogspot.com agree).
    Pushkara degrees (Jataka Parijata 1.58) are in engine/remedies.py.
  - D5, D6, D8, D11 (PVR ch. 6, pp. 54-56, free from the author). D11's stated use is a guardrail subject: computed, never read.
  - The sixty D60 parts by name (BPHS 6.34-40 as read from the Sanskrit e-text through an agent; even signs reversed,
    6.40). Which part a planet falls in = the half-degree count - our reading; the verses do not label each name good or
    bad - the good/bad mark shown is Wikipedia's (secondary, unverified, and its names differ in places).
Nothing here is tested.
"""
from __future__ import annotations
import argparse
from engine.chart import build_chart, RASHI_NAMES, RASHI_LORD, NAK_LIST

NAKSPAN = 360 / 27
FIRE, EARTH, AIR, WATER = {1, 5, 9}, {2, 6, 10}, {3, 7, 11}, {4, 8, 12}
PUSHKARA_NAV = {"fire": [(20, 23 + 1 / 3), (26 + 2 / 3, 30)], "earth": [(6 + 2 / 3, 10), (13 + 1 / 3, 16 + 2 / 3)],
                "air": [(16 + 2 / 3, 20), (23 + 1 / 3, 26 + 2 / 3)], "water": [(0, 3 + 1 / 3), (6 + 2 / 3, 10)]}
D60_NAMES = ["Ghora", "Rakshasa", "Deva", "Kubera", "Yaksha", "Kinnara", "Bhrashta", "Kulaghna", "Garala", "Vahni", "Maya",
             "Purishaka", "Apampati", "Marutvan", "Kala", "Sarpa", "Amrita", "Indu", "Mridu", "Komala", "Heramba", "Brahma",
             "Vishnu", "Maheshvara", "Deva", "Ardra", "Kalinasha", "Kshitisha", "Kamalakara", "Gulika", "Mrityukala",
             "Davagni", "Ghora", "Yama", "Kantaka", "Sudha", "Amrita", "Purnanishakara", "Vishadagdha", "Kulanta", "Mukhya",
             "Vamshakshaya", "Utpata", "Kala", "Saumya", "Komala", "Sheetala", "Karaladamshtra", "Chandrasya", "Praveena",
             "Kalapavaka", "Dandabhrit", "Nirmala", "Saumya", "Krura", "Atisheetala", "Amrita", "Payodhi", "Bhramana", "Chandrarekha"]
# Wikipedia's benefic (B) / malefic (M) marks by position, odd-sign order (secondary; names there differ in places)
D60_WIKI = "MMBBBBMMMMMMBBMBBBBBBBBBBBMBBMMMMMMMBBBMMBMMBBBBMMBMBBBBBBMB"


def _elem(s): return "fire" if s in FIRE else "earth" if s in EARTH else "air" if s in AIR else "water"
def _star_lord(lon): return NAK_LIST[int(lon % 360 // NAKSPAN)]["lord"]
def _star(lon): return NAK_LIST[int(lon % 360 // NAKSPAN)]["name"]


def yogi(chart):
    P = chart["planets"]
    y = (P["Sun"]["lon"] + P["Moon"]["lon"] + 93 + 1 / 3) % 360
    a = (y + 186 + 2 / 3) % 360
    s = int(y // 30) + 1
    return {"yogi_point": round(y, 2), "yogi_star": _star(y), "yogi_planet": _star_lord(y),
            "avayogi_point": round(a, 2), "avayogi_star": _star(a), "avayogi_planet": _star_lord(a),
            "duplicate_yogi": RASHI_LORD[s - 1], "duplicate_note": "lord of the sign of the Yogi point (one of three readings on the web)",
            "source": "dekhopanchang.com; tuningmymelody.blogspot.com (modern web)"}


def pushkara_navamsa(chart):
    out = []
    for p, x in list(chart["planets"].items()) + [("Lagna", {"rashi": chart["lagna"]["rashi"], "deg": chart["lagna"]["lon"] % 30})]:
        if any(a <= x["deg"] < b for a, b in PUSHKARA_NAV[_elem(x["rashi"])]): out.append(p)
    return out


def d5(lon):
    r = int(lon % 360 // 30) + 1; part = int((lon % 30) // 6)
    return [1, 11, 9, 3, 7][part] if r % 2 == 1 else [2, 6, 12, 10, 8][part]


def d6(lon):
    r = int(lon % 360 // 30) + 1; part = int((lon % 30) // 5)
    return ((1 if r % 2 == 1 else 7) - 1 + part) % 12 + 1


def d8(lon):
    r = int(lon % 360 // 30) + 1; part = int((lon % 30) // 3.75)
    start = {0: 1, 1: 9, 2: 5}[(r - 1) % 3]           # movable Aries, fixed Sagittarius, dual Leo
    return (start - 1 + part) % 12 + 1


def d11(lon):
    r = int(lon % 360 // 30) + 1; part = int((lon % 30) // (30 / 11))
    start = (1 - (r - 1) - 1) % 12 + 1                # count r signs backward from Aries, Aries = 1
    return (start - 1 + part) % 12 + 1


def d60_part(lon):
    r = int(lon % 360 // 30) + 1; i = int((lon % 30) * 2)
    k = i if r % 2 == 1 else 59 - i
    return {"index": k + 1, "name": D60_NAMES[k], "wiki_mark": "benefic" if D60_WIKI[k] == "B" else "malefic"}


def analyse(chart):
    rows = {}
    for p, x in list(chart["planets"].items()) + [("Lagna", {"lon": chart["lagna"]["lon"]})]:
        L = x["lon"]
        rows[p] = {"D5": RASHI_NAMES[d5(L) - 1], "D6": RASHI_NAMES[d6(L) - 1], "D8": RASHI_NAMES[d8(L) - 1],
                   "D11": RASHI_NAMES[d11(L) - 1], "D60": d60_part(L)}
    return {"yogi": yogi(chart), "pushkara_navamsa": pushkara_navamsa(chart), "vargas": rows}


def findings(chart):
    a = analyse(chart); y = a["yogi"]; out = []
    out.append({"id": "SP.yogi", "part": 7, "weight": "note", "rule": "sphutas",
                "text": f"Yogi planet {y['yogi_planet']} (Yogi point in {y['yogi_star']}); Avayogi planet {y['avayogi_planet']}; "
                        f"Duplicate Yogi {y['duplicate_yogi']} - modern web rule, untested."})
    if a["pushkara_navamsa"]:
        out.append({"id": "SP.pushkara_navamsa", "part": 2, "weight": "note", "rule": "sphutas",
                    "text": f"In a Pushkara navamsa (element table, modern web): {', '.join(a['pushkara_navamsa'])}."})
    return out


def markdown(chart):
    a = analyse(chart); y = a["yogi"]
    L = ["\n## 25. Yogi and Avayogi, Pushkara navamsa, D5-D11 and the D60 parts (built 7 Dec 2026, round 3; untested)\n",
         f"Yogi point {y['yogi_point']} deg in {y['yogi_star']} - Yogi planet **{y['yogi_planet']}**; Avayogi point {y['avayogi_point']} deg in "
         f"{y['avayogi_star']} - Avayogi planet **{y['avayogi_planet']}**; Duplicate Yogi {y['duplicate_yogi']} ({y['duplicate_note']}). Source: {y['source']}.  ",
         f"In a Pushkara navamsa: {', '.join(a['pushkara_navamsa']) or 'none'} (aaps.space; gkayapilla.blogspot.com).\n",
         "| Point | D5 (fame, authority) | D6 (troubles) | D8 (sudden events, disputes) | D60 part (BPHS 6.34-40) | Wikipedia's mark |", "|---|---|---|---|---|---|"]
    for p, r in a["vargas"].items():
        L.append(f"| {p} | {r['D5']} | {r['D6']} | {r['D8']} | {r['D60']['index']} {r['D60']['name']} | {r['D60']['wiki_mark']} (secondary) |")
    L += ["", "- D5, D6, D8, D11 from PVR ch. 6. D11 is computed (in the JSON) but never read: its stated use is a guardrail subject.",
          "- The D60 part is read only with an exact birth time (it changes every 2 minutes of birth time); never spoken as a fact about past lives."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ("date", "time")]
    ap.add_argument("lat", type=float); ap.add_argument("lon", type=float); ap.add_argument("tz")
    a = ap.parse_args(argv); print(markdown(build_chart(a.date, a.time, a.lat, a.lon, a.tz)))


if __name__ == "__main__":
    main()
