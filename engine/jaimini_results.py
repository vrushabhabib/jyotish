"""Results read from the Karakamsa, the arudha padas and the Upapada; the raja yogas of BPHS 39-40 that were not yet
coded; the Moon yoga of BPHS 37.2-4; the details of renunciation (BPHS 79.9-13, Brihat Jataka 15.1-2). Built 7 Dec 2026.

Every rule is taken from the project's own source notes, never from memory:
  kb/sources/bphs/ch31-40.md   BPHS 33 (Karakamsa), 37 (Moon yogas), 39 (raja yogas), 40 (connection with rulers)
  kb/sources/bphs/ch21-30.md   BPHS 29 (arudha pada), 30 (Upapada, later verses)
  kb/sources/bphs-verse-readings.md   BPHS 30.1-16 (Upapada), 79 (renunciation)
  kb/sources/bphs/ch71-80.md   BPHS 79 (renunciation)
  kb/sources/brihat-jataka/ch01-28.md   Brihat Jataka 15 (renunciation)
Each result carries its verse in "source". Steps the verses do not fix are marked "convention ours" (CONVENTIONS).

Reused from the engine (nothing recomputed differently):
  atmakaraka etc. - engine.analysis.chara_karakas, 7-karaka scheme ("seven") as engine.analysis.analyse does
  karakamsa      - the navamsa sign of the atmakaraka (engine.analysis.analyse); planets are counted from it by their
                   rasi-chart signs, as engine.yogas_extra does for BPHS 39.11
  arudhas        - engine.analysis.arudha (BPHS 29.2-5 exception included); Upapada = arudha of the 12th
  renunciation   - engine.yogas_extra.detect ids pravrajya_* (BPHS 79.2-8, 79.14-15)
  war            - engine.analysis.states (within 1 deg); winner as engine.shadbala.yuddha_bala (lower longitude)
  day / night    - engine.dashas_bphs.birth_time_kind

GUARDRAILS: verses on length of life, the end of life, bodily complaints, the number or sex of children, losing a
spouse, and verses that pin a moral label on the native are read but never used; they are listed in EXCLUDED.

Interface: analyse(chart) -> dict; findings(chart) -> list; markdown(chart) -> str; CLI
  python3 -m engine.jaimini_results DATE TIME LAT LON TZ
"""
from __future__ import annotations
import sys
from engine.chart import RASHI_NAMES, RASHI_LORD, PLANET_ORDER
from engine.analysis import (View, SEVEN, NAT_BENEFIC, NAT_MALEFIC, KENDRA, TRIKONA, EXALT, DEBIL, OWN,
                             hfrom, sign_at, aspects_sign, chara_karakas, arudha, states)

F33 = "kb/sources/bphs/ch31-40.md"
F29 = "kb/sources/bphs/ch21-30.md"
FVR = "kb/sources/bphs-verse-readings.md"
F79 = "kb/sources/bphs/ch71-80.md"
FBJ = "kb/sources/brihat-jataka/ch01-28.md"

BEN = [p for p in PLANET_ORDER if p in NAT_BENEFIC]          # Moon, Mercury, Jupiter, Venus (engine's fixed list)
MAL = [p for p in PLANET_ORDER if p in NAT_MALEFIC]          # Sun, Mars, Saturn, Rahu, Ketu
NODE_SIGN = {"Rahu": 11, "Ketu": 8}                          # co-lords of Aquarius and Scorpio (engine.dashas_bphs.CO_LORD)
ORDER = {"Sun": "an ascetic (tapasvi)", "Moon": "a skull-bearer (kapali)", "Mars": "a red-robed order",
         "Mercury": "a single-staff order", "Jupiter": "a mendicant monk (yati)", "Venus": "a wheel-bearer",
         "Saturn": "a naked ascetic (nirgranthika)"}                                                  # BPHS 79.2-3
DEITY = {"Sun": "Shiva", "Moon": "Gauri", "Venus": "Lakshmi", "Mars": "Skanda", "Mercury": "Vishnu",
         "Saturn": "Vishnu", "Jupiter": "Shiva", "Rahu": "Durga or lesser spirits"}                    # BPHS 33.63-73

CONVENTIONS = {
    "karakamsa_count": "Planets are counted from the Karakamsa by their rasi-chart signs (as engine.yogas_extra does "
                       "for BPHS 39.11); some read them in the navamsa chart - convention ours.",
    "benefic": "Natural benefics are the engine's fixed list (Moon, Mercury, Jupiter, Venus); malefics Sun, Mars, "
               "Saturn, Rahu, Ketu - convention ours (the waxing/waning Moon and Mercury's company are not tested).",
    "aspect": "'Aspected' means Parashari graha aspect by sign (engine.analysis.ASPECTS, nodes 5/7/9); 'joined or "
              "aspected' adds same sign - convention ours (Jaimini sign aspects are not used here).",
    "strong": "'Strong' = in own sign or exaltation in the rasi chart - convention ours.",
    "full_moon": "'Full Moon' (33.14) = Moon 120-240 deg from the Sun - convention ours.",
    "pairs": "Where a verse names two planets together ('Moon and Venus', 'Saturn and Rahu') both must be there; where "
             "it lists planets as sources (29.16-22: Venus, Sun, Rahu) each counts alone - convention ours.",
    "pk": "Child-significator (putrakaraka) taken from the engine's 7-karaka list (fifth planet); BPHS 32.13-16 as read "
          "makes it share the mother's planet - the alternative is also tested and stated when it differs.",
    "grade_39_3": "39.3-5 full / half / quarter: both planets of the connected pair strong = full, one = half, "
                  "neither = quarter - convention ours (the verse says 'by strength').",
    "graha_arudha": "29.6 graha arudha: count from the planet's sign to the sign it owns, the same again; the 29.4-5 "
                    "exception (landing on the start or its 7th -> 10th from there) applied as for houses; Rahu owns "
                    "Aquarius, Ketu Scorpio; two signs -> the stronger by engine.dashas_bphs.sign_stronger (29.7) - "
                    "convention ours.",
    "noon": "39.40 midday / midnight = midpoint of sunrise and sunset / of sunset and next sunrise; two and a half "
            "nadis = 60 minutes after it - convention ours.",
    "excellent_division": "39.43 'an excellent division' read as the lagna vargottama (same sign in D1 and D9), "
                          "parallel to 39.42; nodes not counted among the four aspecting planets - convention ours.",
    "war": "Planetary war: engine.analysis.states (within 1 deg); the loser is the one with the higher longitude "
           "(engine.shadbala, Raman's simplification) - convention ours.",
    "renunciation_giver": "The giver of 79.2-3 is the strongest of the group by engine.dashas_bphs.planet_stronger; "
                          "79.7-8 give Saturn; 79.14-15 name no order, Jupiter or Saturn in the 9th is taken as the "
                          "planet to test; all distinct givers count as 'equal' for 79.11-13 - convention ours.",
    "upapada": "Upapada = arudha of the 12th (engine.analysis); some schools take the 2nd (bphs-verse-readings.md).",
    "a_other": "29.35 applied to A3, A4, A9, A10, A11 with the usual meaning of each house - convention ours; A5 "
               "(children) left out by project rule.",
}

EXCLUDED = [
    ("BPHS 33.2-8 (part)", "Karakamsa in Aries, Gemini, Cancer, Leo, Virgo, Scorpio, Sagittarius: dangers and bodily complaints"),
    ("BPHS 33.17 (part)", "Venus in the Karakamsa: the length-of-life clause"),
    ("BPHS 33.18 (part)", "Rahu or Ketu in the Karakamsa: the 'thief' label"),
    ("BPHS 33.19-29", "dangers, harm and slurs from the Karakamsa"),
    ("BPHS 33.30-31", "2nd from the Karakamsa: conduct toward others' spouses (moral label)"),
    ("BPHS 33.36 (part)", "Mars and Rahu in the 5th from the Karakamsa: a bodily complaint"),
    ("BPHS 33.46 (part)", "benefic in the 6th from the Karakamsa: 'lazy' (moral label)"),
    ("BPHS 33.48 (part)", "7th from the Karakamsa: Saturn 'sickly', Rahu - the spouse's loss"),
    ("BPHS 33.49", "8th from the Karakamsa: length of life"),
    ("BPHS 33.51-56", "9th from the Karakamsa with malefics: moral labels"),
    ("BPHS 33.62 (part)", "11th from the Karakamsa with malefics: 'unfair means' (moral label)"),
    ("BPHS 33.76 (part)", "malefic aspect on the mantra yoga: 'uses it to harm' (moral label)"),
    ("BPHS 33.77-84", "chemistry, medicine and named bodily complaints"),
    ("BPHS 33.93-94", "Ketu in the 2nd or 3rd: halting speech (bodily)"),
    ("BPHS 29.9 (part)", "11th from the arudha with malefics: 'unfair means' (moral label)"),
    ("BPHS 29.23-24", "nodes in the 7th from the arudha: stomach complaint, early greying"),
    ("BPHS 29.35 (part)", "A5 from the arudha lagna: children"),
    ("BPHS 30.3-4 (part)", "happiness from children"),
    ("BPHS 30.8", "2nd from the Upapada debilitated: loss of the spouse"),
    ("BPHS 30.11-13", "without a spouse in later life"),
    ("BPHS 30.16", "Saturn and Rahu in the 2nd from the Upapada: spouse given up or lost"),
    ("BPHS 30.17-22", "the spouse's bodily complaints"),
    ("BPHS 30.23-30", "children from the 9th of the Upapada (number and sex)"),
    ("BPHS 30.31-36", "siblings from the arudha: losses"),
    ("BPHS 30.37, 30.41", "'a thief' (moral label)"),
    ("BPHS 30.42-43", "teeth and speech (bodily); the reference point is also unclear in our notes"),
]

NOT_BUILT = [
    ("BPHS 33.9", "benefics in the Karakamsa and in the navamsa lagna: which chart to place planets in for the second "
                  "point is not settled in our notes"),
    ("BPHS 33.74", "'the same from the 6th from the Amatya-karaka': the starting sign is not fixed in our notes"),
    ("BPHS 33.95-98", "Kemadruma from the Karakamsa / pada (equal malefics in the 2nd and 8th) - not asked for here"),
    ("BPHS 29.13-15", "'many aspects and argalas' on the 11th - no count given"),
    ("BPHS 29.36", "already coded as rj_arudha_pair (BPHS 39.23) in engine.yogas_extra"),
    ("BPHS 29.37", "general instruction; no separate condition"),
    ("BPHS 40.13", "already in kb/yogas/yogas.json as lagna_karma_exchange"),
]


# --------------------------------------------------------------------------------------------- context
class _X:
    def __init__(self, chart):
        self.c = chart
        self.v = v = View(chart)
        self.S = v.s
        self.lag = v.lag
        self.H = {p: v.house(p) for p in PLANET_ORDER}
        self.ck = chara_karakas(v)
        k = self.ck["seven"]
        self.ak, self.amk, self.pk = k["AK"], k["AmK"], k["PK"]
        self.ksa = chart["planets"][self.ak]["D9"]
        self.al, self.a7, self.ul = arudha(v, 1), arudha(v, 7), arudha(v, 12)
        self.L = {h: v.lord(h) for h in range(1, 13)}

    def occ(self, s): return [p for p in PLANET_ORDER if self.S[p] == s]
    def asp(self, s): return [p for p in PLANET_ORDER if self.S[p] != s and aspects_sign(p, self.S[p], s)]
    def touch(self, s): return self.occ(s) + self.asp(s)
    def touched(self, p, q): return p != q and (self.S[p] == self.S[q] or aspects_sign(q, self.S[q], self.S[p]))
    def strong(self, p): return self.v.strong(p)
    def exalted(self, p): return p in SEVEN and self.S[p] == EXALT[p]
    def debil(self, p): return p in SEVEN and self.S[p] == DEBIL[p]


def _n(s): return RASHI_NAMES[s - 1]


def _ls(xs): return ", ".join(xs) if xs else "none"


def _o(n): return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n, "th")


def _hit(out, id_, family, part, verse, file, text, convention=None, **data):
    out.append({"id": "JR." + id_, "family": family, "part": part, "verse": verse,
                "source": f"{verse} ({file})", "text": text, "convention": convention, "data": data})


# --------------------------------------------------------------------------------------------- shared: 29.25-28, 30
def _wealth_points(x, out, ref, label, fam, idp, verse_note=""):
    """BPHS 29.25-28 and 29.30 from a reference sign (the arudha lagna; 29.29 says the same from the Karakamsa)."""
    for h in (7, 2):
        s = sign_at(ref, h)
        jvm = [p for p in ("Jupiter", "Venus", "Moon") if x.S[p] == s]
        if jvm:
            grade = {3: "all three - the fullest form", 2: "two of the three", 1: "one of the three"}[len(jvm)]
            v = "BPHS 29.25" if h == 7 else "BPHS 29.27 (as 29.25)"
            _hit(out, f"{idp}.jvm{h}", fam, 7, v + verse_note, F29,
                 f"{_ls(jvm)} in the {_o(h)} from the {label} ({_n(s)}) - {grade}: the text reads wealth.")
        ex = [p for p in SEVEN if x.S[p] == s and x.exalted(p)]
        if ex:
            v = "BPHS 29.26" if h == 7 else "BPHS 29.27 (as 29.26)"
            _hit(out, f"{idp}.ex{h}", fam, 7, v + verse_note, F29,
                 f"Exalted {_ls(ex)} in the {_o(h)} from the {label} ({_n(s)}): the text reads wealth and a good name.")
    s2 = sign_at(ref, 2)
    mjv = [p for p in ("Mercury", "Jupiter", "Venus") if x.S[p] == s2 and x.exalted(p)]
    if mjv:
        _hit(out, f"{idp}.mjv_ex2", fam, 7, "BPHS 29.28" + verse_note, F29,
             f"Exalted {_ls(mjv)} in the 2nd from the {label}: the text reads wealth.", CONVENTIONS["strong"])
    words = {"Mercury": "lordship of a whole country (very high standing)", "Jupiter": "all-knowing (great learning)",
             "Venus": "a poet and a speaker"}
    for p in ("Mercury", "Jupiter", "Venus"):
        if x.S[p] == s2:
            _hit(out, f"{idp}.{p.lower()}2", fam, 6 if p == "Mercury" else 3, "BPHS 29.30" + verse_note, F29,
                 f"{p} in the 2nd from the {label} ({_n(s2)}): the text reads {words[p]}.")


# --------------------------------------------------------------------------------------------- 1. Karakamsa (BPHS 33)
def karakamsa(x, out):
    k = x.ksa; fam = "karakamsa"; C = CONVENTIONS["karakamsa_count"]
    occ = lambda h: x.occ(sign_at(k, h))
    # 33.2-8 the sign itself (the good readings only)
    sign_res = {2: (6, "happiness from four-footed animals"), 7: (6, "a trader, skilled with cloth"),
                10: (6, "gain from water creatures, shells, pearls and coral"), 11: (6, "a maker of tanks and reservoirs"),
                12: (13, "liberation (moksha)")}
    if k in sign_res:
        part, t = sign_res[k]
        mal = [p for p in MAL if p in x.touch(k)]; ben = [p for p in BEN if p in x.touch(k)]
        t2 = f"Karakamsa in {_n(k)}: the text reads {t}."
        if mal and not ben:
            t2 += f" The same verse says malefic aspect removes the good: {_ls(mal)} join or aspect it, no benefic."
        _hit(out, "ks.sign", fam, part, "BPHS 33.2-8", F33, t2, CONVENTIONS["aspect"])
    # 33.13-18 planet in the Karakamsa -> work
    work = {"Sun": "work in a ruler's service", "Jupiter": "good works, devotion to knowledge, knowing scripture",
            "Venus": "an officer of the state; passionate", "Saturn": "following the family's customary work",
            "Rahu": "an archer, a maker of metal machines, or a doctor for poisons",
            "Ketu": "dealing in elephants (large animals)"}
    for p in occ(1):
        if p == "Moon":
            el = (x.v.lon["Moon"] - x.v.lon["Sun"]) % 360
            if 120 <= el <= 240:
                ven = "Venus" in x.touch(k)
                _hit(out, "ks.moon", fam, 6, "BPHS 33.14", F33,
                     "Full Moon in the Karakamsa: the text reads enjoyments and learning" +
                     (", more so as Venus joins or aspects it." if ven else "."), CONVENTIONS["full_moon"])
            continue
        if p in ("Mars", "Mercury"):
            if x.strong(p):
                t = {"Mars": "bears arms, lives by fire, or a chemist",
                     "Mercury": "arts and crafts, skill in trade, intelligence"}[p]
                _hit(out, f"ks.{p.lower()}", fam, 6, "BPHS 33.15-16", F33,
                     f"Strong {p} in the Karakamsa: the text reads {t}.", CONVENTIONS["strong"])
            continue
        _hit(out, f"ks.{p.lower()}", fam, 6, "BPHS 33.13-18", F33,
             f"{p} in the Karakamsa ({_n(k)}): the text reads {work[p]}.", C)
    # 33.32 3rd
    m3 = [p for p in occ(3) if p in MAL]; b3 = [p for p in occ(3) if p in BEN]
    if m3: _hit(out, "ks.3m", fam, 3, "BPHS 33.32", F33, f"Malefic {_ls(m3)} in the 3rd from the Karakamsa: the text reads bravery.", C)
    if b3: _hit(out, "ks.3b", fam, 3, "BPHS 33.32", F33, f"Benefic {_ls(b3)} in the 3rd from the Karakamsa: the text reads a timid nature.", C)
    # 33.33-35 4th: the house
    o4 = occ(4); kinds = []
    if {"Moon", "Venus"} <= set(o4) or any(x.exalted(p) for p in o4): kinds.append("a mansion")
    if {"Saturn", "Rahu"} <= set(o4): kinds.append("a house of stone")
    if {"Mars", "Ketu"} <= set(o4): kinds.append("a house of brick")
    if "Jupiter" in o4: kinds.append("a house of wood")
    if "Sun" in o4: kinds.append("a house of thatch")
    if kinds:
        _hit(out, "ks.4", fam, 7, "BPHS 33.33-35", F33,
             f"{_ls(o4)} in the 4th from the Karakamsa ({_n(sign_at(k, 4))}): the text reads {' / '.join(kinds)}.",
             CONVENTIONS["pairs"])
    # 33.36-40 5th
    arms = {"Sun": "the sword", "Mars": "the spear", "Saturn": "the bow", "Rahu": "metal machines", "Ketu": "clocks (instruments)"}
    o5 = occ(5)
    a = [f"{arms[p]} ({p})" for p in o5 if p in arms]
    if a: _hit(out, "ks.5arms", fam, 6, "BPHS 33.36-40", F33, "In the 5th from the Karakamsa the text names skill with " + ", ".join(a) + ".", C)
    if "Mercury" in o5: _hit(out, "ks.5me", fam, 13, "BPHS 33.36-40", F33, "Mercury in the 5th from the Karakamsa: the text reads an ascetic.", C)
    if "Venus" in o5: _hit(out, "ks.5ve", fam, 3, "BPHS 33.36-40", F33, "Venus in the 5th from the Karakamsa: the text reads a poet and a speaker.", C)
    # 33.41-45, 85-92 learning from the Karakamsa or its 5th
    learn = {"Venus": "a lesser author, a poet, eloquent", "Mercury": "less again - a Mimamsaka (interpreter of texts)",
             "Mars": "a logician", "Saturn": "not at ease speaking in assemblies", "Sun": "Vedanta and music",
             "Moon": "Sankhya and Yoga, literature, a singer", "Rahu": "mathematics and astrology", "Ketu": "mathematics and astrology"}
    for h in (1, 5):
        o = occ(h); where = "the Karakamsa" if h == 1 else "the 5th from the Karakamsa"
        got = []
        if "Moon" in o and "Jupiter" in o:
            got.append("Moon with Jupiter - an author, skilled in all learning")
        elif "Jupiter" in o:
            got.append("Jupiter without the Moon - knows everything, an author, knows Veda and Vedanta, a grammarian but no speaker")
        for p in o:
            if p in learn and not (p == "Moon" and "Jupiter" in o):
                got.append(f"{p} - {learn[p]}")
        if got:
            _hit(out, f"ks.learn{h}", fam, 3, "BPHS 33.41-45, 85-92", F33, f"Learning, from {where}: " + "; ".join(got) + ".", C)
    # 33.46 6th malefic: farmer
    m6 = [p for p in occ(6) if p in MAL]
    if m6: _hit(out, "ks.6", fam, 6, "BPHS 33.46", F33, f"Malefic {_ls(m6)} in the 6th from the Karakamsa: the text reads farming.", C)
    # 33.47-48 7th: the spouse
    o7 = occ(7); sp = []
    if {"Moon", "Jupiter"} <= set(o7): sp.append("very beautiful (Moon and Jupiter)")
    if "Venus" in o7: sp.append("passionate (Venus)")
    if "Mercury" in o7: sp.append("skilled in arts (Mercury)")
    if "Sun" in o7: sp.append("kept within the spouse's own family (Sun)")
    if "Saturn" in o7: sp.append("older in age, of an ascetic temper (Saturn)")
    if sp:
        _hit(out, "ks.7", fam, 10, "BPHS 33.47-48", F33,
             f"7th from the Karakamsa ({_n(sign_at(k, 7))}) holds {_ls(o7)}: the text describes the spouse as " + "; ".join(sp)
             + ". The verse speaks of a wife; read it for the spouse. Classical wording - soften.", CONVENTIONS["pairs"])
    # 33.50 9th benefics
    b9 = [p for p in occ(9) if p in BEN]
    if b9 and not [p for p in occ(9) if p in MAL]:
        _hit(out, "ks.9", fam, 13, "BPHS 33.50", F33,
             f"Benefic {_ls(b9)} in the 9th from the Karakamsa: the text reads devotion to teachers and keeping to one's dharma.", C)
    # 33.57-60 10th
    o10 = occ(10); b10 = [p for p in o10 if p in BEN]; m10 = [p for p in o10 if p in MAL]
    if b10: _hit(out, "ks.10b", fam, 6, "BPHS 33.57", F33, f"Benefic {_ls(b10)} in the 10th from the Karakamsa: the text reads steady wealth, depth, strength and intelligence.", C)
    if m10: _hit(out, "ks.10m", fam, 6, "BPHS 33.58", F33, f"Malefic {_ls(m10)} in the 10th from the Karakamsa: the text reads losses in trade and little comfort from the father.", C)
    if {"Mercury", "Venus"} <= set(o10):
        _hit(out, "ks.10mv", fam, 6, "BPHS 33.59", F33, "Mercury and Venus in the 10th from the Karakamsa: the text reads much gain in trade and great works.", C)
    if {"Sun", "Moon"} <= set(o10) and aspects_sign("Jupiter", x.S["Jupiter"], sign_at(k, 10)) and x.S["Jupiter"] != sign_at(k, 10):
        _hit(out, "ks.10sm", fam, 6, "BPHS 33.60", F33, "Sun and Moon in the 10th from the Karakamsa aspected by Jupiter: the text reads gaining a kingdom (very high authority).", C)
    # 33.61-62 11th
    o11 = occ(11)
    if [p for p in o11 if p in BEN]: _hit(out, "ks.11b", fam, 7, "BPHS 33.61", F33, f"Benefic in the 11th from the Karakamsa ({_ls([p for p in o11 if p in BEN])}): the text reads happiness from siblings and gain in all work.", C)
    if [p for p in o11 if p in MAL]: _hit(out, "ks.11m", fam, 7, "BPHS 33.62", F33, f"Malefic in the 11th from the Karakamsa ({_ls([p for p in o11 if p in MAL])}): the text reads fame and boldness.", C)
    # 33.63-73 12th
    o12 = occ(12); b12 = [p for p in o12 if p in BEN]; m12 = [p for p in o12 if p in MAL]
    if b12: _hit(out, "ks.12b", fam, 7, "BPHS 33.63", F33, f"Benefic {_ls(b12)} in the 12th from the Karakamsa: the text reads good spending.", C)
    if m12: _hit(out, "ks.12m", fam, 7, "BPHS 33.63", F33, f"Malefic {_ls(m12)} in the 12th from the Karakamsa: the text reads spending on poor causes.", C)
    good = [p for p in b12 if p in SEVEN and (x.exalted(p) or x.S[p] in OWN[p])]
    if good: _hit(out, "ks.12hereafter", fam, 13, "BPHS 33.64-65", F33, f"{_ls(good)} exalted or in own sign in the 12th from the Karakamsa: the text reads a good hereafter.", C)
    if "Ketu" in o12:
        if b12: _hit(out, "ks.12moksha", fam, 13, "BPHS 33.66-68", F33, f"Ketu with benefic {_ls(b12)} in the 12th from the Karakamsa: the text reads liberation.", C)
        others = [p for p in o12 if p != "Ketu"]
        dt = "; ".join(f"{p} - {DEITY[p]}" for p in others if p in DEITY) if others else "Ketu alone - Ganesha or Skanda"
        _hit(out, "ks.12deity", fam, 13, "BPHS 33.69-73", F33, f"Ketu in the 12th from the Karakamsa; the deity worshipped, by the planet with Ketu: {dt}.", C)
    # 33.75-76 trines
    tri = [p for h in (1, 5, 9) for p in occ(h) if p in MAL]
    if len(tri) >= 2:
        helpb = [b for b in BEN if any(x.touched(m, b) for m in tri)]
        _hit(out, "ks.mantra", fam, 13, "BPHS 33.75-76", F33,
             f"Malefics {_ls(tri)} in the trines from the Karakamsa: the text reads knowledge of mantra and tantra"
             + (f"; benefic {_ls(helpb)} joins or aspects them - used to help others." if helpb else "."),
             "Two malefics counted across the three trine signs together - convention ours.")
    # 29.29: 29.25-28 read again from the Karakamsa
    _wealth_points(x, out, k, "Karakamsa", fam, "ks.w", " via 29.29")


# --------------------------------------------------------------------------------------------- 2. arudha (BPHS 29)
def arudha_results(x, out):
    al = x.al; fam = "arudha"; s11, s12 = sign_at(al, 11), sign_at(al, 12)
    t11, t12 = x.touch(s11), x.touch(s12)
    if t11:
        bt = [p for p in t11 if p in BEN]
        _hit(out, "al.11", fam, 7, "BPHS 29.8-9", F29,
             f"11th from the arudha lagna ({_n(s11)}) joined or aspected by {_ls(t11)}: the text reads wealth and comfort"
             + (f"; benefic {_ls(bt)} - by fair means." if bt else "."), CONVENTIONS["aspect"])
    if all(p in t11 for p in SEVEN):
        _hit(out, "al.11all", fam, 7, "BPHS 29.10-11", F29, "All seven planets join or aspect the 11th from the arudha lagna: the text reads a ruler or one like a ruler.",
             "'All planets' = the seven - convention ours.")
    if t11 and not t12:
        _hit(out, "al.11no12", fam, 7, "BPHS 29.12", F29, "The 11th from the arudha lagna is joined or aspected and the 12th is not: the text reads gain without obstacles.")
    if t12:
        bt = [p for p in t12 if p in BEN]; mt = [p for p in t12 if p in MAL]
        how = []
        if bt: how.append(f"benefic {_ls(bt)} - on good causes")
        if mt: how.append(f"malefic {_ls(mt)} - on poor causes")
        _hit(out, "al.12", fam, 7, "BPHS 29.16-17", F29,
             f"12th from the arudha lagna ({_n(s12)}) joined or aspected by {_ls(t12)}: the text reads much expense; " + "; ".join(how) + ".",
             CONVENTIONS["aspect"])
    def sources(t):
        r = []
        vsr = [p for p in ("Venus", "Sun", "Rahu") if p in t]
        if vsr: r.append(f"through rulers / the state ({_ls(vsr)})" + (", more so with the Moon's aspect" if "Moon" in x.asp(s12) else ""))
        if "Mercury" in t: r.append("among kin (Mercury)")
        if "Jupiter" in t: r.append("through taxes (Jupiter)")
        if "Saturn" in t and "Mars" in t: r.append("through brothers (Saturn with Mars)")
        return r
    r12 = sources(t12)
    if r12:
        if "Mercury" in t12 and any(m in x.asp(s12) for m in MAL):
            r12 = [s.replace("among kin (Mercury)", "among kin, through quarrels (Mercury, with a malefic aspect)") for s in r12]
        _hit(out, "al.12src", fam, 7, "BPHS 29.18-21", F29, "Expense from the 12th of the arudha lagna: " + "; ".join(r12) + ".", CONVENTIONS["pairs"])
    r11 = sources(x.occ(s11))
    if r11:
        _hit(out, "al.11src", fam, 7, "BPHS 29.22", F29, "The same planets in the 11th from the arudha lagna give gain: " + "; ".join(r11).replace(", more so with the Moon's aspect", "") + ".", CONVENTIONS["pairs"])
    _wealth_points(x, out, al, "arudha lagna", fam, "al.w")
    for p, t in (("Mercury", "lordship of a country"), ("Jupiter", "all-knowing"), ("Venus", "a poet and a speaker")):
        if x.S[p] == al:
            _hit(out, f"al.in.{p.lower()}", fam, 6 if p == "Mercury" else 3, "BPHS 30.39", F29, f"{p} in the arudha lagna ({_n(al)}): the text reads {t}.")
    # A7 and AL
    d = hfrom(x.a7, al)
    strong_in = [p for p in SEVEN if x.strong(p) and x.S[p] in (al, x.a7)]
    if d in (1, 4, 7, 10, 5, 9) or strong_in:
        why = f"A7 ({_n(x.a7)}) is house {d} from AL ({_n(al)})" + (f"; strong {_ls(strong_in)} in one of them" if strong_in else "")
        _hit(out, "al.a7wealth", fam, 7, "BPHS 29.31", F29, why + ": the text reads wealth and renown.", CONVENTIONS["strong"])
    elif d in (6, 8, 12):
        _hit(out, "al.a7poor", fam, 7, "BPHS 29.32", F29, f"A7 ({_n(x.a7)}) is house {d} from AL ({_n(al)}): the text reads a lack of wealth.")
    if d in (1, 4, 7, 10, 5, 9):
        _hit(out, "al.a7friend", fam, 10, "BPHS 29.34", F29, f"A7 is house {d} from AL (kendra or trine): the text reads friendship between husband and wife.")
    elif d in (6, 8, 12):
        _hit(out, "al.a7enemy", fam, 10, "BPHS 29.34", F29, f"A7 is house {d} from AL (6th, 8th or 12th): the text reads friction between husband and wife.")
    else:
        _hit(out, "al.a7none", fam, 10, "BPHS 29.34", F29, f"A7 is house {d} from AL: the verse gives no reading for this distance.")
    good_h = {1, 3, 4, 5, 6, 7, 9, 10, 11}
    st = [p for p in SEVEN if x.strong(p) and hfrom(x.S[p], al) in good_h]
    if st:
        _hit(out, "al.couple", fam, 10, "BPHS 29.33", F29,
             f"Strong {_ls(st)} in the arudha lagna, its 7th, a kendra, trine or growing house from it: the text reads happiness between husband and wife.",
             CONVENTIONS["strong"])
    meaning = {3: "siblings", 4: "mother and home", 9: "father and fortune", 10: "work", 11: "gains"}
    rel = []
    for h, m in meaning.items():
        dd = hfrom(arudha(x.v, h), al)
        if dd in (1, 4, 7, 10, 5, 9): rel.append(f"A{h} ({m}) house {dd} from AL - friendship / gain")
        elif dd in (6, 8, 12): rel.append(f"A{h} ({m}) house {dd} from AL - enmity / loss")
    if rel:
        _hit(out, "al.others", fam, 12, "BPHS 29.35", F29, "Other padas from the arudha lagna: " + "; ".join(rel) + ".", CONVENTIONS["a_other"])
    for h in (7, 12):
        s = sign_at(al, h)
        if "Rahu" in x.touch(s):
            _hit(out, f"al.rahu{h}", fam, 3, "BPHS 30.38", F29, f"Rahu joins or aspects the {h}th from the arudha lagna: the text reads wisdom and great fortune.",
                 "'The 7th or 12th' counted from the arudha lagna; Rahu's 5/7/9 aspect - convention ours.")


# --------------------------------------------------------------------------------------------- 3. Upapada (BPHS 30)
def upapada(x, out):
    ul = x.ul; fam = "upapada"; s2 = sign_at(ul, 2)
    sun_dig = (x.c["planets"]["Sun"].get("dignity") or "").lower()
    sun_ok = any(w in sun_dig for w in ("exalt", "own", "moola", "friend"))
    def malefic(p): return p in MAL and not (p == "Sun" and sun_ok)                       # 30.6
    def mal_sign(s):
        L = RASHI_LORD[s - 1]; return L in MAL and not (L == "Sun" and sun_ok)
    Lul = RASHI_LORD[ul - 1]
    bt = [p for p in BEN if p in x.touch(ul)]
    mt = [p for p in x.touch(ul) if malefic(p)]
    if RASHI_LORD[ul - 1] in BEN and bt:
        _hit(out, "ul.good", fam, 10, "BPHS 30.3-4", FVR, f"Upapada in {_n(ul)} (a benefic's sign) joined or aspected by benefic {_ls(bt)}: the text reads full happiness from the spouse.",
             CONVENTIONS["aspect"])
    if mt or mal_sign(ul):
        what = (f"malefic {_ls(mt)} joins or aspects it" if mt else "") + ("; " if mt and mal_sign(ul) else "") + (f"it is a malefic's sign ({Lul})" if mal_sign(ul) else "")
        if bt:
            _hit(out, "ul.hard_cancel", fam, 10, "BPHS 30.4-6", FVR, f"Upapada: {what}, but benefic {_ls(bt)} joins or aspects it - the verse says this removes the harder reading.",
                 "Sun not counted as malefic when exalted, own or friend's sign (30.6).")
        else:
            _hit(out, "ul.hard", fam, 10, "BPHS 30.4-6", FVR, f"Upapada: {what}, with no benefic help - the text reads a pull toward renunciation, or marriage hard to secure. Classical wording - soften.",
                 "Sun not counted as malefic when exalted, own or friend's sign (30.6).")
    b2a = [p for p in BEN if p in x.asp(s2)]; b2o = [p for p in BEN if p in x.occ(s2)]
    if b2a or (RASHI_LORD[s2 - 1] in BEN and b2o):
        _hit(out, "ul.2good", fam, 10, "BPHS 30.7", FVR, f"2nd from the Upapada ({_n(s2)}): " + (f"benefic aspect from {_ls(b2a)}" if b2a else f"a benefic's sign holding {_ls(b2o)}")
             + " - the text reads the good result for the marriage.", "Either clause taken alone - convention ours.")
    ex2 = [p for p in SEVEN if x.exalted(p) and (x.S[p] == s2 or (x.S[p] != s2 and aspects_sign(p, x.S[p], s2)))]
    if ex2:
        _hit(out, "ul.2ex", fam, 10, "BPHS 30.9", FVR, f"Exalted {_ls(ex2)} joins or aspects the 2nd from the Upapada: the text reads more than one marriage, and good looks.",
             "The 'exalted navamsa' clause of 30.9 is not tested - convention ours.")
    if ul == 3 or s2 == 3:
        _hit(out, "ul.gemini", fam, 10, "BPHS 30.10", FVR, "Gemini is the Upapada or its 2nd: the text reads more than one marriage.")
    fam_good = [p for p in (Lul, "Venus") if x.exalted(p)]; fam_low = [p for p in (Lul, "Venus") if x.debil(p)]
    if fam_good: _hit(out, "ul.family", fam, 10, "BPHS 30.14", FVR, f"Exalted {_ls(fam_good)} (Upapada lord {Lul}; Venus the fixed spouse-significator): the text reads a spouse from a good family.")
    if fam_low: _hit(out, "ul.family_low", fam, 10, "BPHS 30.14", FVR, f"Debilitated {_ls(fam_low)} (Upapada lord {Lul}; Venus): the text reads the reverse - a spouse from a humbler family.")
    bl = sorted(set(p for p in BEN if p in x.touch(ul) or p in x.touch(s2)), key=PLANET_ORDER.index)
    if bl: _hit(out, "ul.looks", fam, 10, "BPHS 30.15", FVR, f"Benefic {_ls(bl)} joins or aspects the Upapada or its 2nd: the text reads a good-looking, good-natured spouse.")
    w = [p for p in BEN if x.S[p] in (s2, sign_at(x.al, 2))]
    if w: _hit(out, "ul.wealth", fam, 7, "BPHS 30.40", F29, f"Benefic {_ls(w)} in the 2nd from the Upapada or from the arudha lagna: the text reads wealth and intelligence.")


# --------------------------------------------------------------------------------------------- 4. graha arudha (29.6)
def graha_arudhas(x):
    from engine.dashas_bphs import sign_stronger
    out = {}
    for p in PLANET_ORDER:
        own = [NODE_SIGN[p]] if p in NODE_SIGN else OWN[p]
        o = own[0] if len(own) == 1 else sign_stronger(x.c, own[0], own[1])
        start = x.S[p]
        a = sign_at(o, hfrom(o, start))
        if hfrom(a, start) in (1, 7):
            a = sign_at(a, 10)
        out[p] = {"sign": _n(a), "house": hfrom(a, x.lag), "from_sign": _n(o), "occupants": x.occ(a)}
    return out


# --------------------------------------------------------------------------------------------- 5. BPHS 40
def rulers(x, out):
    fam = "rulers"; S, L, ak, amk = x.S, x.L, x.ak, x.amk
    amk_l = RASHI_LORD[S[amk] - 1]
    who = [q for q in {amk, amk_l} if q != L[10] and x.touched(L[10], q)]
    if who:
        _hit(out, "40.1", fam, 6, "BPHS 40.1", F33, f"10th lord {L[10]} joined or aspected by {_ls(sorted(who))} (the Amatya-karaka {amk} or its sign's lord {amk_l}): the text reads a leading place at court.", CONVENTIONS["aspect"])
    s11 = sign_at(x.lag, 11)
    if S[L[11]] != s11 and aspects_sign(L[11], S[L[11]], s11) and not [m for m in MAL if m in x.asp(s11)]:
        _hit(out, "40.2", fam, 6, "BPHS 40.2", F33, f"11th aspected by its own lord {L[11]} and free of malefic aspect: the text reads a leading place at court.",
             "The bracketed '[with] the 10th' of our notes is not tested - convention ours.")
    m = []
    if S[amk] == S[ak]: m.append(f"with the Atma-karaka {ak}")
    if x.strong(amk) and any(S[b] == S[amk] for b in BEN if b != amk): m.append("strong, with a benefic")
    if x.H[amk] in (1, 5, 9): m.append(f"in house {x.H[amk]}")
    if m: _hit(out, "40.3-5", fam, 6, "BPHS 40.3-5", F33, f"Amatya-karaka {amk} " + "; ".join(m) + ": the text reads a ruler's minister.", CONVENTIONS["strong"])
    if hfrom(S[amk], S[ak]) in (1, 4, 7, 10, 5, 9):
        _hit(out, "40.6", fam, 6, "BPHS 40.6", F33, f"Amatya-karaka {amk} in house {hfrom(S[amk], S[ak])} from the Atma-karaka {ak}: the text reads a ruler's favour.")
    def mal_36(ref): return all(any(S[q] == sign_at(ref, h) for q in MAL) for h in (3, 6))
    if mal_36(S[ak]) and mal_36(x.al) and mal_36(x.lag):
        _hit(out, "40.7", fam, 6, "BPHS 40.7", F33, "Malefics in the 3rd and 6th from the Atma-karaka, the arudha lagna and the lagna: the text reads a commander.",
             "All three reference points required - convention ours.")
    if (x.H[ak] in (1, 4, 7, 10, 5, 9) or x.strong(ak)) and x.touched(ak, L[9]):
        _hit(out, "40.8", fam, 6, "BPHS 40.8", F33, f"Atma-karaka {ak} in a kendra, trine, own sign or exaltation, joined or aspected by the 9th lord {L[9]}: the text reads a minister.")
    if RASHI_LORD[S["Moon"] - 1] == ak and x.H[ak] == 1 and any(S[b] == S[ak] for b in BEN if b != ak):
        _hit(out, "40.9", fam, 6, "BPHS 40.9", F33, f"Atma-karaka {ak}, lord of the Moon's sign, in the lagna with a benefic: the text reads the chief minister yoga, in later years.")
    if x.H[ak] in (5, 7, 10, 9) and any(S[b] == S[ak] for b in BEN if b != ak):
        _hit(out, "40.10", fam, 7, "BPHS 40.10", F33, f"Atma-karaka {ak} with a benefic in house {x.H[ak]}: the text reads wealth through a ruler's patronage.")
    a9 = arudha(x.v, 9)
    if a9 == x.lag or x.H[ak] == 9:
        _hit(out, "40.11", fam, 6, "BPHS 40.11", F33, ("The arudha of the 9th falls on the lagna" if a9 == x.lag else f"Atma-karaka {ak} in the 9th") + ": the text reads connection with rulers.")
    if S[L[11]] == s11 and not [mm for mm in MAL if mm in x.asp(s11)] and any(S[b] == S[ak] for b in BEN if b != ak):
        _hit(out, "40.12", fam, 7, "BPHS 40.12", F33, f"11th lord {L[11]} in the 11th without malefic aspect, and the Atma-karaka with a benefic: the text reads gains from the court.")
    if S["Venus"] == sign_at(S[ak], 4) and S["Moon"] == sign_at(S[ak], 4):
        _hit(out, "40.14", fam, 6, "BPHS 40.14", F33, "Venus and Moon in the 4th from the Atma-karaka: the text reads the marks of royalty.")
    for a in dict.fromkeys([L[1], ak]):
        if a != L[5] and S[a] == S[L[5]] and x.H[a] in (1, 4, 7, 10, 5, 9):
            _hit(out, f"40.15.{a.lower()}", fam, 6, "BPHS 40.15", F33, f"{a} ({'lagna lord' if a == L[1] else 'Atma-karaka'}) joined with the 5th lord {L[5]} in house {x.H[a]}: the text reads a ruler's friend.")


# --------------------------------------------------------------------------------------------- 6. BPHS 39
def _noon_midnight(chart):
    from engine import ephemeris as E
    i = chart["input"]; jd = i["jd_ut"]
    days = [E.sun_times(jd + d, i["lat"], i["lon"]) for d in (-1, 0, 1)]
    noons = [(r + s) / 2 for r, s in days]
    mids = [(days[k][1] + days[k + 1][0]) / 2 for k in range(2)]
    for kind, pts in (("midday", noons), ("midnight", mids)):
        for t in pts:
            if 0 <= jd - t <= 1 / 24:
                return kind, round((jd - t) * 1440)
    return None, None


def raja39(x, out):
    fam = "raja39"; S, L, ak, pk = x.S, x.L, x.ak, x.pk
    def grade(a, b):
        n = x.strong(a) + x.strong(b); return {2: "full", 1: "half", 0: "quarter"}[n]
    pairs = [("Atma-karaka", ak, "child-significator", pk), ("lagna lord", L[1], "5th lord", L[5])]
    pk_b = x.ck["seven_bphs"]["PK"]
    for la, a, lb, b in pairs:
        if a != b and x.v.linked(a, b):
            _hit(out, f"39.3.{a.lower()}_{b.lower()}", fam, 6, "BPHS 39.3-5", F33,
                 f"{la} {a} connected with the {lb} {b}: raja yoga, {grade(a, b)} result by strength.",
                 CONVENTIONS["grade_39_3"] + " " + CONVENTIONS["pk"])
    if pk_b != pk and ak != pk_b and x.v.linked(ak, pk_b) != x.v.linked(ak, pk):
        _hit(out, "39.3.alt", fam, 6, "BPHS 39.3-5", F33,
             f"With the text's own child-significator ({pk_b}, BPHS 32.13-16) the Atma-karaka pair is "
             + ("connected" if x.v.linked(ak, pk_b) else "not connected") + " - the reading differs from the usual list.", CONVENTIONS["pk"])
    ben_sign = lambda s: RASHI_LORD[s - 1] in BEN
    if ben_sign(S[ak]) and ben_sign(x.ksa):
        kb = [b for b in BEN if hfrom(S[b], x.ksa) in KENDRA]
        if len(kb) >= 2:
            _hit(out, "39.22.ruler", fam, 6, "BPHS 39.22", F33, f"Atma-karaka {ak} in a benefic sign and navamsa, benefics {_ls(kb)} in kendras from that navamsa: the text reads a ruler.",
                 "'Benefics' plural = two or more; " + CONVENTIONS["karakamsa_count"])
        else:
            _hit(out, "39.22.wealth", fam, 7, "BPHS 39.22", F33, f"Atma-karaka {ak} in a benefic's sign ({_n(S[ak])}) and a benefic's navamsa ({_n(x.ksa)}): the text reads wealth.")
    lv = x.c["lagna"].get("vargas", {})
    for p in SEVEN:
        if not x.exalted(p): continue
        hits = []
        for name, ps, ls in (("rasi", S[p], x.lag), ("drekkana", x.c["planets"][p].get("D3"), lv.get("D3")),
                             ("navamsa", x.c["planets"][p].get("D9"), lv.get("D9"))):
            if ps and ls and ps != ls and aspects_sign(p, ps, ls): hits.append(name)
        if len(hits) >= 2:
            _hit(out, f"39.25.{p.lower()}", fam, 6, "BPHS 39.25", F33,
                 f"Exalted {p} aspects the lagna in the {', '.join(hits)} chart{'s' if len(hits) > 1 else ''}"
                 + (" - all three." if len(hits) == 3 else " - two of three (lesser form)."),
                 "Exaltation tested in the rasi chart; aspect only, not joining; 'two of them' (said of the special lagnas in 39.24) applied here too - convention ours.")
    lords = [L[h] for h in (4, 10, 2, 11)]
    if all(S[q] != x.lag and aspects_sign(q, S[q], x.lag) for q in lords):
        _hit(out, "39.29", fam, 6, "BPHS 39.29", F33, f"Lagna aspected by the lords of the 4th, 10th, 2nd and 11th ({_ls(list(dict.fromkeys(lords)))}): raja yoga.")
    s11 = sign_at(x.al, 11)
    if S["Venus"] != s11 and aspects_sign("Venus", S["Venus"], s11):
        _hit(out, "39.30", fam, 6, "BPHS 39.30", F33, f"Venus aspects the 11th from the arudha lagna ({_n(s11)}): raja yoga.")
    db = [p for p in SEVEN if x.debil(p) and x.H[p] in (6, 8, 3, 11) and aspects_sign(p, S[p], x.lag)]
    if db:
        _hit(out, "39.31", fam, 6, "BPHS 39.31", F33, f"Debilitated {_ls(db)} in house {', '.join(str(x.H[p]) for p in db)} aspects the lagna: raja yoga.")
    try:
        kind, mins = _noon_midnight(x.c)
    except Exception:                                                 # noqa: BLE001 - needs the birth instant
        kind = None
    if kind:
        _hit(out, "39.40", fam, 6, "BPHS 39.40", F33, f"Birth {mins} minutes after {kind} (within two and a half nadis): raja yoga. Birth-time sensitive.", CONVENTIONS["noon"])
    if lv.get("D9") == x.lag:
        asp = [p for p in SEVEN if p != "Moon" and S[p] != x.lag and aspects_sign(p, S[p], x.lag)]
        if len(asp) >= 4:
            _hit(out, "39.43", fam, 6, "BPHS 39.43", F33, f"Lagna vargottama, aspected by {len(asp)} planets other than the Moon ({_ls(asp)}): raja yoga.", CONVENTIONS["excellent_division"])


# --------------------------------------------------------------------------------------------- 7. BPHS 37.2-4
def moon37(x, out, kind=None):
    from engine.shadbala import compound_rel
    fam = "moon37"; nd = x.c["planets"]["Moon"]["D9"]; nl = RASHI_LORD[nd - 1]
    lons = {p: x.c["planets"][p]["lon"] for p in SEVEN}
    good_nav = nl == "Moon" or compound_rel("Moon", nl, lons) == 2
    if kind is None:
        try:
            from engine.dashas_bphs import birth_time_kind
            kind = birth_time_kind(x.c)
        except Exception:                                             # noqa: BLE001
            kind = None
    if kind not in ("day", "night"):
        _hit(out, "37.2", fam, 7, "BPHS 37.2-4", F33, f"Moon yoga of 37.2-4 not judged: birth is at {kind or 'an unknown time'} (day or night needed).")
        return
    q = "Jupiter" if kind == "day" else "Venus"
    asp = x.S[q] != x.S["Moon"] and aspects_sign(q, x.S[q], x.S["Moon"])
    where = "own" if nl == "Moon" else f"great friend {nl}'s"
    if good_nav and asp:
        _hit(out, "37.2", fam, 7, "BPHS 37.2-4", F33, f"Moon in its {where} navamsa ({_n(nd)}), {kind} birth, aspected by {q}: the text reads wealth and happiness.",
             "Great friend = compound (natural + temporal) friendship, engine.shadbala.compound_rel; aspect only - convention ours.")
    elif not good_nav and not asp:
        _hit(out, "37.4", fam, 7, "BPHS 37.2-4", F33, f"Moon in {nl}'s navamsa ({_n(nd)}, not own or a great friend's), {kind} birth, not aspected by {q}: the text reads the reverse - little wealth from this yoga.",
             "Great friend = compound friendship (engine.shadbala.compound_rel) - convention ours.")


# --------------------------------------------------------------------------------------------- 8. renunciation details
def renunciation(x, out):
    from engine.yogas_extra import detect
    from engine.dashas_bphs import planet_stronger
    fam = "renunciation"
    base = [y for y in detect(x.v) if y["id"].startswith("pravrajya")]
    if not base: return
    givers = []
    for y in base:
        if y["id"] == "pravrajya_4":
            grp = [p for p in y["planets"] if p in SEVEN]
            g = grp[0]
            for p in grp[1:]: g = planet_stronger(x.c, g, p)
            givers.append(g)
        elif y["id"] == "pravrajya_moon_saturn":
            givers.append("Saturn")
        elif y["id"] == "pravrajya_jupiter_9":
            givers.append("Jupiter" if x.H["Jupiter"] == 9 else "Saturn")
    givers = list(dict.fromkeys(givers))
    _hit(out, "rn.base", fam, 13, "BPHS 79.2-8, 79.14-15", F79,
         "Renunciation yoga present (" + ", ".join(y["id"] for y in base) + "); giver" + ("s" if len(givers) > 1 else "") + ": "
         + "; ".join(f"{g} - {ORDER.get(g, 'order not named')}" for g in givers) + ".", CONVENTIONS["renunciation_giver"])
    _st, wars = states(x.v)
    lon = x.v.lon
    for a, b in wars:
        loser = b if (lon[b] - lon[a]) % 360 < 180 else a
        winner = a if loser == b else b
        if loser in givers:
            aspd = [q for q in PLANET_ORDER if q != loser and aspects_sign(q, x.S[q], x.S[loser]) and x.S[q] != x.S[loser]]
            _hit(out, f"rn.war.{loser.lower()}", fam, 13, "BPHS 79.9-10; Brihat Jataka 15.1", F79 + "; " + FBJ,
                 f"Giver {loser} is defeated in planetary war by {winner}: the text reads that the vow taken is given up."
                 + (f" Aspected by {_ls(aspd)} as well: seeks initiation without getting it (Brihat Jataka 15.2)." if aspd else ""), CONVENTIONS["war"])
    for g in givers:
        if x.c["planets"][g].get("combust"):
            _hit(out, f"rn.combust.{g.lower()}", fam, 13, "BPHS 79.4-5; Brihat Jataka 15.2", F79 + "; " + FBJ,
                 f"Giver {g} is combust: the text reads a follower devoted to that order, not initiated.")
    if len(givers) >= 2:
        _hit(out, "rn.several", fam, 13, "BPHS 79.11-13", F79,
             "Several givers (" + _ls(givers) + "): the text reads each of their orders taken in turn, each in its planet's dasha.",
             CONVENTIONS["renunciation_giver"])


# --------------------------------------------------------------------------------------------- public
def analyse(chart, kind=None):
    x = _X(chart); hits = []
    karakamsa(x, hits); arudha_results(x, hits); upapada(x, hits)
    rulers(x, hits); raja39(x, hits); moon37(x, hits, kind); renunciation(x, hits)
    return {"atmakaraka": x.ak, "amatyakaraka": x.amk, "putrakaraka": x.pk,
            "karakamsa": {"sign": _n(x.ksa), "house_d1": hfrom(x.ksa, x.lag), "occupants": x.occ(x.ksa)},
            "AL": _n(x.al), "A7": _n(x.a7), "UL": _n(x.ul),
            "graha_arudha": graha_arudhas(x), "results": hits,
            "conventions": CONVENTIONS, "excluded": [{"verse": v, "why": w} for v, w in EXCLUDED],
            "not_built": [{"verse": v, "why": w} for v, w in NOT_BUILT]}


def findings(chart, a=None):
    a = a or analyse(chart); out = []
    ks = a["karakamsa"]
    out.append({"id": "JR.karakamsa", "part": 2, "weight": "note", "rule": "jaimini_results",
                "text": f"Atma-karaka {a['atmakaraka']}; Karakamsa {ks['sign']} (house {ks['house_d1']} of the rasi chart); "
                        f"arudha lagna {a['AL']}, A7 {a['A7']}, Upapada {a['UL']} (BPHS 29.2-5, 30.2-3, 33.1)."})
    ga = a["graha_arudha"]
    out.append({"id": "JR.graha_arudha", "part": 2, "weight": "note", "rule": "jaimini_results",
                "text": "Arudha of each planet (BPHS 29.6-7): " + "; ".join(f"{p} {g['sign']} (house {g['house']})" for p, g in ga.items()) + "."})
    for h in a["results"]:
        out.append({"id": h["id"], "part": h["part"], "weight": "note", "rule": "jaimini_results",
                    "text": f"{h['text']} ({h['verse']})"})
    return out


def markdown(chart):
    a = analyse(chart); ks = a["karakamsa"]
    L = ["\n## 22. Karakamsa, arudha and upapada results; raja yogas of BPHS 39-40 (built 7 Dec 2026)\n",
         f"Atma-karaka {a['atmakaraka']}, Amatya-karaka {a['amatyakaraka']}, child-significator {a['putrakaraka']} (7-karaka scheme). "
         f"Karakamsa {ks['sign']} (house {ks['house_d1']}; holds {_ls(ks['occupants'])}). AL {a['AL']}, A7 {a['A7']}, Upapada {a['UL']}.\n"]
    titles = {"karakamsa": "Karakamsa (BPHS 33; 29.29)", "arudha": "Arudha lagna (BPHS 29; 30.38-39)",
              "upapada": "Upapada (BPHS 30.3-16, 30.40)", "rulers": "Connection with rulers (BPHS 40)",
              "raja39": "Raja yogas (BPHS 39, items not coded elsewhere)", "moon37": "Moon yoga (BPHS 37.2-4)",
              "renunciation": "Renunciation details (BPHS 79.9-13; Brihat Jataka 15.1-2)"}
    for fam, t in titles.items():
        hs = [h for h in a["results"] if h["family"] == fam]
        L.append(f"**{t}**")
        if not hs:
            L.append("- nothing in this chart meets these verses.\n"); continue
        for h in hs:
            L.append(f"- {h['text']} [{h['verse']}]" + (" *(convention)*" if h["convention"] else ""))
        L.append("")
    L.append("**Arudha of each planet (BPHS 29.6-7)** - no results are given for these in the verses read; listed for reference.\n")
    L.append("| Planet | Counted to | Arudha | House | Occupants |"); L.append("|---|---|---|---|---|")
    for p, g in a["graha_arudha"].items():
        L.append(f"| {p} | {g['from_sign']} | {g['sign']} | {g['house']} | {_ls(g['occupants'])} |")
    L.append("\n**Conventions (ours, not in the verses read)**")
    for k, v in a["conventions"].items(): L.append(f"- {k}: {v}")
    L.append("\n**Read but not used (project rule)**")
    for e in a["excluded"]: L.append(f"- {e['verse']}: {e['why']}")
    L.append("\n**Not built**")
    for e in a["not_built"]: L.append(f"- {e['verse']}: {e['why']}")
    L.append("\nAll classical wording; none of it has been tested against lives by us.")
    return "\n".join(L)


if __name__ == "__main__":
    from engine.chart import build_chart
    a = sys.argv[1:]
    if len(a) < 5:
        print("usage: python3 -m engine.jaimini_results DATE TIME LAT LON TZ"); sys.exit(2)
    print(markdown(build_chart(a[0], a[1], float(a[2]), float(a[3]), a[4])))
