"""Remedies linked to the chart, Ishta devata, and Pushkara degrees. Built 7 Dec 2026.

    python3 -m engine.remedies DATE TIME LAT LON TZ

Rules (kb/remedies/remedies.md; kb/sources/added-2026-12-07.md). Animal gifts in BPHS 84 are not relayed (KB rule):
  - BPHS ch. 84: worship, japa count, material and gift per planet (the table in kb/remedies/remedies.md section 1).
  - PVR ch. 34: a gem only for a functional benefic (lagna lord, a trine lord, a yoga-giver) that runs a dasha or makes a
    good yoga; never the gem of a functional malefic; never a maraka's gem in its own dasha. Grains for charity, good
    deeds and deities per planet (Table 78).
  - Ishta devata: the deity of the strongest planet in the 12th from the atmakaraka in the navamsa (PVR p.457); when
    that house is empty, the lord of that sign is taken - our convention.
  - Pushkara degrees (Jataka Parijata 1.58, already read): a planet within one degree is on an auspicious degree.
Non-harm rules of kb/remedies/remedies.md section 0 apply to every line: optional, free first, no fear, no expense the
person cannot easily afford, the person's own faith. No remedy has a tested effect.
"""
from __future__ import annotations
import argparse
from engine.chart import build_chart, RASHI_NAMES, RASHI_LORD, varga_rashi
from engine.analysis import View, functional

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
BPHS84 = {"Sun": ("copper", 7000, None), "Moon": ("crystal", 11000, "conch"), "Mars": ("red sandalwood", 10000, None),
          "Mercury": ("gold", 9000, "gold"), "Jupiter": ("gold", 19000, "garments"), "Venus": ("silver", 16000, None),
          "Saturn": ("iron", 23000, None), "Rahu": ("lead", 18000, "iron utensils"), "Ketu": ("bell-metal", 17000, "blanket or grain")}
GEM = {"Sun": "ruby", "Moon": "pearl", "Mars": "red coral", "Mercury": "emerald", "Jupiter": "yellow sapphire",
       "Venus": "diamond", "Saturn": "blue sapphire", "Rahu": "hessonite", "Ketu": "cat's eye"}
GRAIN = {"Sun": "wheat", "Moon": "rice", "Mars": "toor dal", "Mercury": "moong dal", "Jupiter": "chickpeas",
         "Venus": "white grain", "Saturn": "sesame", "Rahu": "black gram", "Ketu": "mixed grain"}
DEED = {"Sun": "help at a temple or for a father figure", "Moon": "support music or care for mothers", "Mars": "support a gym or sport",
        "Mercury": "help students and scholars", "Jupiter": "support teachers and learned people", "Venus": "support artists and poets",
        "Saturn": "help manual workers and the elderly", "Rahu": "support research or a pilgrimage", "Ketu": "give time to meditation"}
DEITY = {"Sun": "Shiva or Rama", "Moon": "Gauri, Lalita, Saraswati or Krishna", "Mars": "Hanuman, Rudra, Kartikeya or Narasimha",
         "Mercury": "Vishnu (Narayana)", "Jupiter": "Vishnu, Dattatreya or one's guru", "Venus": "Lakshmi or Parvati",
         "Saturn": "Vishnu or Brahma", "Rahu": "Durga or Narasimha", "Ketu": "Ganesha"}
WEEKDAY = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday", "Jupiter": "Thursday",
           "Venus": "Friday", "Saturn": "Saturday", "Rahu": "Saturday", "Ketu": "Tuesday"}
PUSHKARA_DEG = {1: 21, 2: 14, 3: 18, 4: 8, 5: 19, 6: 9, 7: 24, 8: 11, 9: 23, 10: 14, 11: 19, 12: 9}   # JP 1.58


def pushkara(chart):
    return [p for p, x in chart["planets"].items() if abs(x["deg"] - PUSHKARA_DEG[x["rashi"]]) <= 1.0] + \
           (["Lagna"] if abs(chart["lagna"]["lon"] % 30 - PUSHKARA_DEG[chart["lagna"]["rashi"]]) <= 1.0 else [])


def ishta_devata(chart):
    P = chart["planets"]
    ak = max(SEVEN, key=lambda p: P[p]["deg"])
    ka = P[ak]["D9"]; s12 = (ka - 1 + 11) % 12 + 1
    occ = [p for p in P if P[p]["D9"] == s12]
    if occ:
        from engine.dashas_bphs import planet_stronger
        who = occ[0]
        for q in occ[1:]: who = planet_stronger(chart, who, q)
        how = f"strongest planet in the 12th from the karakamsa ({RASHI_NAMES[s12 - 1]})"
    else:
        who = RASHI_LORD[s12 - 1]; how = f"12th from the karakamsa ({RASHI_NAMES[s12 - 1]}) is empty - its lord taken (our convention)"
    return {"atmakaraka": ak, "karakamsa": RASHI_NAMES[ka - 1], "planet": who, "deity": DEITY[who], "how": how,
            "source": "PVR p.457 (modern; Jaimini's sutras not available free)"}


def suggest(chart, when=None):
    v = View(chart); fn = functional(v)["planets"]
    md = chart["dasha"]["current_maha"]["lord"]; ad = chart["dasha"]["current_antar"]["lord"]
    good = [p for p in SEVEN if fn[p]["nature"] == "benefic" or fn[p]["yogakaraka"] or 1 in fn[p]["owns"]]
    bad = [p for p in SEVEN if fn[p]["nature"] == "malefic" and 1 not in fn[p]["owns"]]
    rows = []
    for p in dict.fromkeys([md, ad] + good):
        if p in ("Rahu", "Ketu"):
            rows.append({"planet": p, "why": "runs the current period", "gem": "no (a node: PVR allows only for a good node; not judged here)"})
            continue
        why = []
        if p in (md, ad): why.append("runs the current " + ("main period" if p == md else "sub-period"))
        if p in good: why.append("functional benefic for this lagna" + (" (yoga-giver)" if fn[p]["yogakaraka"] else ""))
        maraka_now = bool(fn[p]["maraka"]) and p in (md, ad)
        gem_ok = p in good and p not in bad and not maraka_now
        rows.append({"planet": p, "why": "; ".join(why),
                     "gem": (GEM[p] + " - allowed by PVR's rule, on trial, only if easily affordable") if gem_ok else
                     ("no - functional malefic (PVR ch. 34)" if p in bad else "no - maraka in its own period (PVR ch. 34)" if maraka_now else "not indicated")})
    for r in rows:
        p = r["planet"]; m, n, gift = BPHS84[p]
        r.update({"japa": f"{n:,} on {WEEKDAY[p]}s (BPHS 84)", "charity": f"{GRAIN[p]} (PVR)" + (f"; BPHS gift: {gift}" if gift else ""),
                  "deed": DEED.get(p, ""), "deity": DEITY.get(p, "")})
    return {"rows": rows, "avoid_gems": [GEM[p] for p in bad], "ishta": ishta_devata(chart), "pushkara": pushkara(chart)}


def markdown(chart):
    s = suggest(chart); i = s["ishta"]
    L = ["\n## 19. Remedies linked to this chart (built 7 Dec 2026) - optional, free first; no tested effect\n",
         "| Planet | Why it is here | Free first: good deed | Japa | Charity | Deity | Gem |", "|---|---|---|---|---|---|---|"]
    for r in s["rows"]:
        L.append(f"| {r['planet']} | {r['why']} | {r['deed']} | {r['japa']} | {r['charity']} | {r['deity']} | {r['gem']} |")
    L += ["", f"Gems never to wear for this lagna (functional malefics): {', '.join(s['avoid_gems']) or 'none'} (PVR ch. 34).  ",
          f"Ishta devata: {i['deity']} - {i['planet']} is the {i['how']}; atmakaraka {i['atmakaraka']}, karakamsa {i['karakamsa']} ({i['source']}).  ",
          f"Planets on a Pushkara (auspicious) degree, Jataka Parijata 1.58: {', '.join(s['pushkara']) or 'none'}.",
          "", "Non-harm rules (kb/remedies/remedies.md section 0): never necessary, urgent or guaranteed; free practices first; "
          "the person's own faith; medical, legal and money problems go to professionals."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ("date", "time")]
    ap.add_argument("lat", type=float); ap.add_argument("lon", type=float); ap.add_argument("tz")
    a = ap.parse_args(argv)
    print(markdown(build_chart(a.date, a.time, a.lat, a.lon, a.tz)))


if __name__ == "__main__":
    main()
