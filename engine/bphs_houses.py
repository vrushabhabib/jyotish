"""House chapters, significator houses, fixed significators, income sources, appearance pointers, women's-chart
verses and the Moon's caution degree (built 7 Dec 2026).

Every rule is taken from the project's own source notes, never from memory:
  kb/sources/bphs/ch11-20.md, ch21-30.md (BPHS ch. 12-23, the house chapters)
  kb/sources/bphs/ch01-10.md (BPHS 3 planet forms, 4 signs, 7.39-42), ch31-40.md (32.18-24), ch71-80.md (75, 80)
  kb/sources/phaladeepika/ch15-26.md (15.20-25)
  kb/sources/brihat-jataka/ch01-28.md (BJ 10, 17, 18.20, 24)
  kb/sources/jataka-parijata/README.md (JP 1.57, 15.43-71)

Every item carries a "source" (the verse) and, where a step is this module's own reading of an unclear line,
"convention" (text beginning "convention ours"). Verses whose wording is about death, length of life, illness,
the number or sex of children, spouse loss or moral labels are never coded as results: they are listed
in EXCLUDED with the verse number and the reason.

General conventions used throughout (convention ours):
  * houses are whole-sign from the lagna (as engine.chart does);
  * benefic / malefic by BPHS 3.11: Sun, Saturn, Mars, waning Moon, Rahu, Ketu malefic; Mercury malefic when
    joined with a malefic; the Moon is waning when it is 180-360 degrees ahead of the Sun;
  * "joined" = same sign; "aspected" = graha aspect of BPHS 26.3-4 (7th for all, Mars 4/8, Jupiter 5/9,
    Saturn 3/10); the nodes' aspects are not counted;
  * "strong" = exalted, moolatrikona or own sign and not combust; "weak" = debilitated, in an enemy's sign or
    combust (the notes give no single definition for these house chapters);
  * "kendra or trine" = houses 1, 4, 7, 10, 5, 9; "a trine from X" = the 5th or 9th from X.

Interface: analyse(chart, sex=None) -> dict; findings(chart, sex=None) -> list; markdown(chart, sex=None) -> str.
CLI: python3 -m engine.bphs_houses DATE TIME LAT LON TZ [--sex F|M]
"""
from __future__ import annotations
import argparse
from engine.chart import build_chart, RASHI_NAMES, RASHI_LORD, RAS, varga_rashi
from engine.analysis import View, SEVEN, KENDRA, DUSTHANA, EXALT, DEBIL, OWN, hfrom, sign_at, aspects_sign

KT = KENDRA | {5, 9}
MOVABLE, FIXED, DUAL = {1, 4, 7, 10}, {2, 5, 8, 11}, {3, 6, 9, 12}
NODES = ("Rahu", "Ketu")
NAT_BEN_SIGN_LORDS = {"Jupiter", "Venus", "Mercury", "Moon"}
CONV_GENERAL = ("convention ours: whole-sign houses; benefics per BPHS 3.11; 'strong' = exalted/moolatrikona/own and "
                "not combust; 'weak' = debilitated, enemy's sign or combust; node aspects not counted")


def _en(s):
    return RAS["rashis"][s - 1]["en"]


# ===================================================================================== chart accessors
class _C:
    """Small accessor layer used by every rule (all conventions in one place)."""

    def __init__(self, chart):
        self.c = chart
        self.v = View(chart)
        self.S = self.v.s
        self.lag = self.v.lag
        self.P = chart["planets"]
        self.H = {p: self.v.house(p) for p in self.S}
        self.L = {h: self.v.lord(h) for h in range(1, 13)}
        el = (self.P["Moon"]["lon"] - self.P["Sun"]["lon"]) % 360
        self.waxing = el < 180
        mal = {"Sun", "Saturn", "Mars", "Rahu", "Ketu"} | (set() if self.waxing else {"Moon"})
        if any(self.S[q] == self.S["Mercury"] for q in mal):
            mal.add("Mercury")
        self.MAL = mal
        self.BEN = {p for p in self.S if p not in mal}

    # -- basic facts
    def hl(self, h): return self.H[self.L[h]]
    def sign(self, h): return sign_at(self.lag, h)
    def occ(self, h): return [p for p in self.S if self.H[p] == h]
    def dig(self, p): return self.P[p].get("dignity", "")
    def ex(self, p): return self.dig(p).startswith("Exalted")
    def deep_ex(self, p): return self.dig(p) == "Exalted (deep)"
    def deb(self, p): return self.dig(p).startswith("Debilitated")
    def own(self, p): return self.dig(p) in ("Own sign", "Moolatrikona")
    def enemy(self, p): return self.dig(p) == "Enemy's sign"
    def friend(self, p): return self.dig(p) == "Friend's sign"
    def comb(self, p): return bool(self.P[p].get("combust"))
    def strong(self, p): return (self.ex(p) or self.own(p)) and not self.comb(p)
    def weak(self, p): return self.deb(p) or self.enemy(p) or self.comb(p)

    def d9(self, p):
        return self.P[p].get("D9") or varga_rashi(self.P[p]["lon"], 9)

    def own_nav(self, p): return p in OWN and self.d9(p) in OWN[p]
    def ben(self, p): return p in self.BEN
    def mal(self, p): return p in self.MAL

    # -- relations
    def with_(self, p, q): return p != q and self.S[p] == self.S[q]
    def aspects(self, q, sign): return q not in NODES and aspects_sign(q, self.S[q], sign)
    def touches(self, q, sign): return self.S[q] == sign or self.aspects(q, sign)
    def ja(self, p, q): return p != q and self.touches(q, self.S[p])        # p joined or aspected by q
    def asp_p(self, p, q): return p != q and self.aspects(q, self.S[p])      # p aspected (only) by q
    def with_any(self, p, group): return any(self.with_(p, q) for q in group)
    def bens_in(self, h): return [p for p in self.occ(h) if self.ben(p)]
    def mals_in(self, h): return [p for p in self.occ(h) if self.mal(p)]
    def ben_touch_h(self, h): return [q for q in self.BEN if self.touches(q, self.sign(h))]
    def mal_touch_h(self, h): return [q for q in self.MAL if self.touches(q, self.sign(h))]
    def ben_asp_h(self, h): return [q for q in self.BEN if self.aspects(q, self.sign(h))]
    def mal_asp_h(self, h): return [q for q in self.MAL if self.aspects(q, self.sign(h))]
    def ben_touch_p(self, p): return [q for q in self.BEN if self.ja(p, q)]
    def mal_with_p(self, p): return [q for q in self.MAL if self.with_(p, q)]
    def ben_with_p(self, p): return [q for q in self.BEN if self.with_(p, q)]

    def enemy_nav(self, p):
        if p not in RAS["planets"]: return False
        return RASHI_LORD[self.d9(p) - 1] in RAS["planets"][p]["enemies"]

    def deb_nav(self, p): return p in DEBIL and self.d9(p) == DEBIL[p]


# ===================================================================================== 1. house chapters
def _house_rules(x: _C):
    """Return (rule list). Each rule: id, chapter, house, source, present, meaning, part, convention."""
    R = []

    def add(rid, house, src, cond, meaning, part, conv=""):
        R.append({"id": "BH." + rid, "chapter": int(src.split()[1].split(".")[0]), "house": house, "source": src,
                  "present": bool(cond), "meaning": meaning, "part": part, "convention": conv})

    H, L, hl, S = x.H, x.L, x.hl, x.S
    L1, L2, L3, L4, L5, L6, L7, L8, L9, L10, L11, L12 = (L[h] for h in range(1, 13))
    lag = x.lag

    # ---- BPHS 12, the lagna
    add("12.1a", 1, "BPHS 12.1", hl(1) in KT, "Lagna lord in a kendra or trine: the text gives general physical ease.", 3)
    add("12.1b", 1, "BPHS 12.1", hl(1) in DUSTHANA and x.mal_with_p(L1),
        "Lagna lord with a malefic in the 6th, 8th or 12th: the text says physical ease is reduced.", 3)
    lag_bad = x.mal_touch_h(1) and not x.ben_asp_h(1)
    moon_bad = [q for q in x.MAL if x.ja("Moon", q)] and not [q for q in x.BEN if x.asp_p("Moon", q)]
    add("12.3", 1, "BPHS 12.3", lag_bad or moon_bad,
        "Lagna or Moon joined or aspected by malefics with no benefic aspect: the text says physical ease is reduced.", 3)
    add("12.4a", 1, "BPHS 12.4", x.bens_in(1), "A benefic in the lagna: the text says good-looking.", 3)
    add("12.4b", 1, "BPHS 12.4", x.mals_in(1) and not x.bens_in(1),
        "A malefic in the lagna and no benefic there: the text withholds the good-looks reading.", 3)
    add("12.4c", 1, "BPHS 12.4", x.ben_touch_h(1), "Lagna joined or aspected by benefics: bodily comfort.", 3)
    add("12.5", 1, "BPHS 12.5", hl(1) in KT or any(H[p] in KT for p in ("Mercury", "Jupiter", "Venus")),
        "Lagna lord, or Mercury, Jupiter or Venus, in a kendra or trine: wealth, intelligence, favour of those in "
        "authority (the verse's span-of-years word is not used).", 3)
    add("12.6", 1, "BPHS 12.6", S[L1] in MOVABLE and [q for q in x.BEN if x.asp_p(L1, q)],
        "Lagna lord in a movable sign aspected by a benefic: fame, wealth, enjoyment, bodily comfort.", 3)
    b3 = ("Mercury", "Jupiter", "Venus")
    add("12.7", 1, "BPHS 12.7", any(H[p] == 1 and H["Moon"] == 1 for p in b3) or any(H[p] in KENDRA for p in b3),
        "Mercury, Jupiter or Venus in the lagna with the Moon, or in a kendra from the lagna: marks of royalty "
        "(the text's phrase for high standing).", 3,
        "convention ours: either alternative is enough; the second is common, so this is a weak marker")

    # ---- BPHS 13, the 2nd
    add("13.1a", 2, "BPHS 13.1-2", hl(2) == 2 or hl(2) in KT, "2nd lord in the 2nd or in a kendra or trine: wealth increases.", 7)
    add("13.1b", 2, "BPHS 13.1-2", hl(2) in DUSTHANA, "2nd lord in the 6th, 8th or 12th: the text says wealth is lost.", 7)
    add("13.2a", 2, "BPHS 13.1-2", x.bens_in(2), "A benefic in the 2nd gives wealth.", 7)
    add("13.2b", 2, "BPHS 13.1-2", x.mals_in(2), "A malefic in the 2nd: the text says it eats into wealth.", 7)
    add("13.3", 2, "BPHS 13.3", L2 == "Jupiter" and (H["Jupiter"] == 2 or x.with_("Jupiter", "Mars")),
        "Jupiter as 2nd lord in the 2nd, or with Mars: wealthy.", 7)
    add("13.4", 2, "BPHS 13.4", hl(2) == 11 or hl(11) == 2 or (hl(2) in KT and hl(11) in KT),
        "2nd lord in the 11th, or 11th lord in the 2nd, or both in kendras or trines: wealthy.", 7)
    tj = lambda p: x.ja(p, "Jupiter") or p == "Jupiter"
    tv = lambda p: x.ja(p, "Venus") or p == "Venus"
    add("13.5", 2, "BPHS 13.5", hl(2) in KENDRA and hfrom(S[L11], S[L2]) in (5, 9)
        and ((tj(L2) and tv(L2)) or (tj(L11) and tv(L11))),
        "2nd lord in a kendra, 11th lord in a trine from it, joined or aspected by Jupiter and Venus: gain of wealth.", 7,
        "convention ours: 'trine from it' = 5th or 9th; Jupiter and Venus must both reach the 2nd or the 11th lord")
    add("13.6", 2, "BPHS 13.6", (hl(2) == 6 and hl(11) == 6) or (x.mal_touch_h(2) and x.mal_touch_h(11)),
        "2nd lord in the 6th with the 11th lord, or the 2nd and 11th both joined or aspected by malefics: the text says "
        "without wealth.", 7)
    add("13.7", 2, "BPHS 13.7", x.comb(L2) and x.comb(L11) and x.mal_with_p(L2) and x.mal_with_p(L11),
        "2nd and 11th lords both combust and with malefics: the text's strongest money-hardship wording.", 7)
    add("13.8", 2, "BPHS 13.8", hl(2) in DUSTHANA and hl(11) in DUSTHANA and H["Mars"] == 11 and H["Rahu"] == 2,
        "2nd and 11th lords in 6/8/12, Mars in the 11th, Rahu in the 2nd: loss of wealth through an official penalty.", 7)
    add("13.9", 2, "BPHS 13.9", H["Jupiter"] == 11 and H["Venus"] == 2 and x.ben_with_p(L2) and x.bens_in(12),
        "Jupiter in the 11th, Venus in the 2nd, 2nd lord with a benefic, a benefic in the 12th: money spent on good works.", 7)
    add("13.10", 2, "BPHS 13.10", x.ex(L2) or x.own(L2),
        "2nd lord in own sign or exalted: supports many people, helpful, well known.", 7)

    # ---- BPHS 14, the 3rd
    add("14.1", 3, "BPHS 14.1", x.ben_touch_h(3), "3rd joined or aspected by benefics: siblings indicated, courageous.", 9)
    s3 = x.sign(3)
    l3m = (L3 == "Mars" and x.touches("Mars", s3)) or (x.with_(L3, "Mars") and (x.touches("Mars", s3) or x.touches(L3, s3)))
    add("14.2", 3, "BPHS 14.2", l3m, "3rd lord with Mars, aspecting or in the 3rd: brothers indicated.", 9,
        "convention ours: the pair's sign must be the 3rd or one of them must aspect it")
    fem = L3 in ("Moon", "Venus") or any(p in ("Moon", "Venus") for p in x.occ(3))
    male = any(p in ("Sun", "Mars", "Jupiter") for p in x.occ(3)) and s3 % 2 == 1
    add("14.4a", 3, "BPHS 14.4", fem, "3rd lord a female planet, or a female planet in the 3rd: a sister indicated.", 9)
    add("14.4b", 3, "BPHS 14.4", male, "A male planet in the 3rd in a male sign: a brother indicated.", 9)
    add("14.6", 3, "BPHS 14.6", any(H[p] in KT or x.ex(p) or x.own(p) or x.friend(p) for p in {"Mars", L3}),
        "Mars or the 3rd lord in a kendra or trine, or in own, exalted or friendly signs: happiness from brothers.", 9,
        "convention ours: 'divisions' read as the sign only")
    add("14.8", 3, "BPHS 14.8-9", x.with_("Mars", "Rahu") and x.deb(L3),
        "Mars with Rahu and the 3rd lord debilitated: elder rather than younger siblings (the text's count is not used).", 9)
    asp3 = [q for q in SEVEN if q != "Moon" and x.aspects(q, S["Moon"])]
    add("14.13a", 3, "BPHS 14.13", H["Moon"] == 3 and asp3 and all(q in ("Sun", "Mars", "Jupiter") for q in asp3),
        "Moon in the 3rd aspected only by male planets: brothers.", 9)
    add("14.13b", 3, "BPHS 14.13", H["Moon"] == 3 and "Venus" in asp3, "Moon in the 3rd aspected by Venus: sisters.", 9)

    # ---- BPHS 15, the 4th
    add("15.2", 4, "BPHS 15.2", (hl(4) == 4 or hl(1) == 4) and x.ben_asp_h(4),
        "4th lord, or lagna lord, in the 4th aspected by a benefic: full happiness of home.", 9)
    add("15.3", 4, "BPHS 15.3", x.ex(L4) or x.own(L4) or x.own_nav(L4),
        "4th lord in own sign, own navamsa or exalted: land, vehicles, houses, music.", 9)
    add("15.4", 4, "BPHS 15.4", (L4 == L10 or x.with_(L4, L10)) and hl(4) in KT,
        "4th lord with the 10th lord in a kendra or trine: a fine house.", 9)
    add("15.5", 4, "BPHS 15.5", x.ben(L4) and x.ben_touch_p(L4) and H["Mercury"] == 1,
        "4th lord a benefic joined or aspected by benefics, Mercury in the lagna: honoured by relatives.", 9)
    add("15.7", 4, "BPHS 15.7", hl(4) in KENDRA and H["Venus"] in KENDRA and x.ex("Mercury"),
        "4th lord in a kendra, Venus in a kendra, Mercury exalted: full happiness from the mother.", 9)
    add("15.8", 4, "BPHS 15.8", H["Sun"] == 4 and H["Saturn"] == 4 and H["Moon"] == 9 and H["Mars"] == 11,
        "Sun and Saturn in the 4th, Moon in the 9th, Mars in the 11th: gain of cattle (livestock, property).", 9,
        "convention ours: '[with it]' in the notes read as Saturn also in the 4th")
    add("15.13", 4, "BPHS 15.10-14", hl(11) == 4 and hl(4) == 11,
        "11th lord in the 4th and 4th lord in the 11th: a vehicle (the text's age is not used).", 9)

    # ---- BPHS 16, the 5th (only the verses outside the guardrails)
    add("16.1", 5, "BPHS 16.1-2", H[L1] == 5 and (hl(5) == 5 or hl(5) in KT),
        "Lagna lord in the 5th and 5th lord in the 5th or in a kendra or trine: the 5th house (children, learning) is "
        "well supported.", 9)
    s5 = x.sign(5)
    add("16.9", 5, "BPHS 16.9", s5 in (3, 6, 10, 11) and H["Saturn"] == 5,
        "5th in a sign of Mercury or Saturn, holding Saturn: the text's adoption pattern (a pointer only, never a "
        "statement to a person).", 13, "convention ours: the Mandi alternative is not tested (Mandi not computed)")
    in5 = len(x.occ(5))
    add("16.11", 5, "BPHS 16.11", in5 >= 6 and hl(5) == 12 and x.strong(L1) and x.strong("Moon"),
        "Six planets in the 5th, 5th lord in the 12th, lagna lord and Moon strong: the text's adoption pattern "
        "(pointer only).", 13)
    add("16.16", 5, "BPHS 16.16", (x.ex(L5) or hl(5) in (2, 5, 9)) and (x.ja(L5, "Jupiter") or L5 == "Jupiter"),
        "5th lord exalted or in the 2nd, 5th or 9th, joined or aspected by Jupiter: fortune through children.", 9)
    v18 = H["Jupiter"] == 5 and x.with_(L5, "Venus")
    v19 = hl(5) in KENDRA and x.with_(L5, "Jupiter")
    v20 = H["Jupiter"] == 9 and (hfrom(S["Venus"], S["Jupiter"]) == 9 or x.with_(L1, "Venus"))
    add("16.18", 5, "BPHS 16.18-20", v18 or v19 or v20,
        "Jupiter, Venus and the 5th lord linked (Jupiter in the 5th with the 5th lord joined to Venus; 5th lord in a "
        "kendra with Jupiter; or Jupiter in the 9th with Venus 9th from it): support for 5th-house matters (the ages "
        "the text gives are not used).", 9,
        "convention ours: in v.20 'or L1 with Venus' is read as an alternative to Venus 9th from Jupiter, Jupiter in the 9th kept")

    # ---- BPHS 17, the 6th: only the money verse
    add("17.26", 6, "BPHS 17.26", hl(11) == 6 and hl(6) == 11,
        "11th lord in the 6th and 6th lord in the 11th: loss of money through rivals.", 7)

    # ---- BPHS 18, the 7th
    s7 = x.sign(7)
    add("18.1", 7, "BPHS 18.1", x.ex(L7) or x.own(L7), "7th lord in own sign or exalted: full happiness from marriage.", 10)
    add("18.4", 7, "BPHS 18.4", x.strong(L7) and x.ben_touch_p(L7),
        "7th lord strong, joined or aspected by benefics: wealth, honour, happiness and good fortune.", 10)
    add("18.5", 7, "BPHS 18.5", x.weak(L7),
        "7th lord debilitated, in an enemy's sign or combust: the text points to more than one marriage (its "
        "health wording on the partner is not used).", 10)
    add("18.6", 7, "BPHS 18.6", S[L7] in (2, 7, 10, 11) and [q for q in x.BEN if x.asp_p(L7, q)],
        "7th lord in a sign of Saturn or Venus aspected by a benefic: the text points to more than one marriage"
        + (" (stronger here: the 7th lord is exalted)." if x.ex(L7) else "."), 10)
    add("18.10", 7, "BPHS 18.10-11", x.mals_in(12) and x.mals_in(7) and H["Moon"] == 5 and not x.waxing,
        "Malefics in the 12th and 7th, waning Moon in the 5th: the partner leads; friction with one's own community.", 10)
    add("18.14", 7, "BPHS 18.14-15", x.ex(L7) and x.bens_in(7) and x.strong(L1) and (H[L1] == 7 or x.with_(L1, L7)),
        "7th lord exalted, a benefic in the 7th, lagna lord strong and joined to the 7th: a partner of good qualities.", 10)
    add("18.16", 7, "BPHS 18.16", x.mals_in(7) or x.mal_with_p(L7),
        "A malefic in the 7th or with the 7th lord: strain on the marriage, more so when weak (the text's harsher "
        "wording is softened here).", 10)
    add("18.18", 7, "BPHS 18.18", H["Moon"] == 7 and hl(7) == 12 and x.weak("Venus"),
        "Moon in the 7th, 7th lord in the 12th, Venus weak: little happiness from marriage.", 10)
    nav7 = varga_rashi((x.c["lagna"]["lon"] + 180) % 360, 9)
    neuter = {3, 6, 10, 11}
    add("18.19", 7, "BPHS 18.19", x.deb(L7) and RASHI_LORD[S[L7] - 1] in ("Sun", "Mars", "Saturn") and x.mal_with_p(L7)
        and (s7 in neuter or nav7 in neuter),
        "7th lord debilitated in a malefic's sign with a malefic, the 7th in a neuter sign or navamsa: two marriages.", 10,
        "convention ours: neuter signs = signs of Mercury and Saturn (BPHS 3.19 neuter planets); 7th navamsa = navamsa of lagna + 180 degrees")
    add("18.20", 7, "BPHS 18.20", H["Mars"] == 7 and H["Venus"] == 7 and H["Saturn"] == 7 and hl(1) == 8,
        "Mars, Venus and Saturn in the 7th, lagna lord in the 8th: the text says three marriages.", 10)
    add("18.21", 7, "BPHS 18.21", S["Venus"] in DUAL and x.ex(RASHI_LORD[S["Venus"] - 1]) and x.strong(L7),
        "Venus in a dual sign whose lord is exalted, 7th lord strong: several marriages.", 10)
    add("18.40", 7, "BPHS 18.40-41", hfrom(S["Moon"], S["Venus"]) == 7 and hfrom(S["Mercury"], S["Moon"]) == 7 and hl(8) == 5,
        "Moon 7th from Venus, Mercury 7th from the Moon, 8th lord in the 5th: the text says three marriages (ages not used).", 10)
    add("18.22a", 7, "BPHS 18.22-34", H["Venus"] in KENDRA or hfrom(S["Venus"], S["Moon"]) in KENDRA,
        "Venus in a kendra from the lagna or the Moon: a marriage-timing pattern (earlier); the ages are not used.", 10)
    add("18.22b", 7, "BPHS 18.22-34", hfrom(S["Saturn"], S["Venus"]) == 7,
        "Saturn 7th from Venus: a marriage-timing pattern (later); the ages are not used.", 10)
    add("18.22c", 7, "BPHS 18.22-34", (hl(2) == 11 and hl(11) == 2) or x.with_(L2, L11),
        "2nd and 11th lords exchanged or together: a marriage-timing pattern; the ages are not used.", 10,
        "convention ours: 'mutual placement' read as exchange or conjunction")
    add("18.22d", 7, "BPHS 18.22-34", RASHI_LORD[S[L7] - 1] in NAT_BEN_SIGN_LORDS,
        "7th lord in a benefic's sign: a marriage-timing pattern; the ages are not used.", 10)

    # ---- BPHS 20, the 9th
    add("20.1", 9, "BPHS 20.1", x.strong(L9) and hl(9) == 9, "9th lord strong in the 9th: fortunate.", 7)
    add("20.2", 9, "BPHS 20.2", H["Jupiter"] == 9 and hl(9) in KENDRA and x.strong(L1),
        "Jupiter in the 9th, 9th lord in a kendra, lagna lord strong: very fortunate.", 7)
    add("20.3", 9, "BPHS 20.3", x.strong(L9) and H["Venus"] == 9 and H["Jupiter"] in KENDRA,
        "9th lord strong, Venus in the 9th, Jupiter in a kendra: a fortunate father.", 9)
    add("20.4", 9, "BPHS 20.4", H["Mars"] in (10, 12) and x.deb(L9),
        "Mars in the 2nd or 4th from the 9th, 9th lord debilitated: the father without wealth.", 9)
    add("20.6", 9, "BPHS 20.6", hl(9) in KENDRA and x.asp_p(L9, "Jupiter"),
        "9th lord in a kendra aspected by Jupiter: the father has vehicles, a ruler or like one.", 9)
    add("20.7", 9, "BPHS 20.7", hl(9) == 10 and hl(10) == 9 and ([q for q in x.BEN if x.asp_p(L9, q) or x.asp_p(L10, q)]),
        "9th lord in the 10th and 10th lord in the 9th, aspected by a benefic: the father wealthy and well known.", 9)
    add("20.8", 9, "BPHS 20.8", x.deep_ex("Sun") and hl(9) == 11,
        "Sun in deep exaltation, 9th lord in the 11th: righteous, dear to those in power, devoted to the father.", 9)
    add("20.9", 9, "BPHS 20.9", H["Sun"] in (1, 5, 9) and hl(9) == 7 and (x.ja(L9, "Jupiter") or L9 == "Jupiter"),
        "Sun in a trine from the lagna, 9th lord in the 7th, joined or aspected by Jupiter: devoted to the father.", 9)
    add("20.10", 9, "BPHS 20.10", hl(9) == 2 and hl(2) == 9,
        "9th lord in the 2nd and 2nd lord in the 9th: fortune, vehicles and fame (the text's age is not used).", 7)
    add("20.11", 9, "BPHS 20.11", hl(1) == 9 and x.with_(L1, L6),
        "Lagna lord in the 9th with the 6th lord: friction with the father (the label on the father is not used).", 9)
    add("20.12", 9, "BPHS 20.12", x.with_(L10, L3) and x.weak(L3) and x.deb(L9) and x.comb(L9),
        "10th lord with a weak 3rd lord, 9th lord debilitated and combust: the text's money-hardship wording.", 7)
    add("20.26", 9, "BPHS 20.26", x.deep_ex("Venus") and x.with_("Venus", L9) and H["Saturn"] == 3,
        "Venus in deep exaltation with the 9th lord, Saturn in the 3rd: lord of much fortune.", 7)
    add("20.27", 9, "BPHS 20.27", H["Jupiter"] == 9 and hl(9) in KENDRA,
        "Jupiter in the 9th, 9th lord in a kendra: great fortune (the text says after 20).", 7)
    add("20.28", 9, "BPHS 20.28", x.deep_ex("Mercury") and hl(9) == 9,
        "Mercury in deep exaltation, 9th lord in the 9th: great fortune (the text says after 36).", 7)
    add("20.29", 9, "BPHS 20.29", hl(1) == 9 and hl(9) == 1 and H["Jupiter"] == 7,
        "Lagna lord in the 9th, 9th lord in the lagna, Jupiter in the 7th: gain of wealth and vehicles.", 7)
    add("20.30", 9, "BPHS 20.30", H["Rahu"] == 5 and hl(5) == 8 and x.deb(L9),
        "Rahu in the 5th (9th from the 9th), its lord in the 8th, 9th lord debilitated: the text says without fortune.", 7)
    add("20.31", 9, "BPHS 20.31", H["Saturn"] == 9 and x.with_("Saturn", "Moon") and x.deb(L1),
        "Saturn with the Moon in the 9th, lagna lord debilitated: the text's money-hardship wording.", 7)

    # ---- BPHS 21, the 10th
    add("21.2", 10, "BPHS 21.2", x.strong(L10) or x.own_nav(L10),
        "10th lord strong (exalted, own sign or own navamsa): happiness from the father, fame, good works.", 6)
    add("21.3a", 10, "BPHS 21.3", x.weak(L10), "10th lord weak: work is impaired.", 6)
    add("21.3b", 10, "BPHS 21.3", H["Rahu"] in KT, "Rahu in a kendra or trine: the text says a performer of great rites.", 6)
    l10b = bool(x.ben_with_p(L10))
    add("21.4a", 10, "BPHS 21.4", l10b and hl(10) not in DUSTHANA,
        "10th lord with a benefic and in a good house: steady gain from officials and in trade.", 6,
        "convention ours: 'good house' = not the 6th, 8th or 12th")
    add("21.4b", 10, "BPHS 21.4", not l10b and hl(10) in DUSTHANA,
        "10th lord without a benefic and in the 6th, 8th or 12th: the reverse of steady gain at work.", 6)
    add("21.5", 10, "BPHS 21.5", x.mals_in(10) and x.mals_in(11),
        "Malefics in the 10th and the 11th: friction with one's own people (the text's moral wording is not used).", 6)
    add("21.6", 10, "BPHS 21.6", hl(10) == 8 and x.with_(L10, "Rahu"),
        "10th lord in the 8th with Rahu: a hard placement for reputation (the text's wording is not used).", 6)
    add("21.8", 10, "BPHS 21.8", x.ex(L10) and x.with_(L10, "Jupiter") and hl(9) == 10,
        "10th lord exalted with Jupiter, 9th lord in the 10th: honour, authority, power.", 6)
    add("21.9", 10, "BPHS 21.9", (hl(11) == 10 and hl(10) == 1) or (hl(11) in KENDRA and hl(10) in KENDRA),
        "11th lord in the 10th and 10th lord in the lagna, or both in kendras: a comfortable life.", 6)
    add("21.10", 10, "BPHS 21.10", x.strong(L10) and S[L10] == 12 and (L10 == "Jupiter" or x.with_(L10, "Jupiter")),
        "10th lord strong in Pisces with Jupiter: clothes, ornaments, comforts.", 6,
        "convention ours: when the 10th lord is Jupiter itself, 'with Jupiter' is taken as met")
    add("21.11", 10, "BPHS 21.11", H["Sun"] == 11 and all(x.with_("Sun", q) for q in ("Rahu", "Mars", "Saturn")),
        "Sun in the 11th with Rahu, Mars and Saturn: one whose work is cut off.", 6)
    add("21.12", 10, "BPHS 21.12", S["Jupiter"] == 12 and x.with_("Jupiter", "Venus") and x.strong(L1) and x.ex("Moon"),
        "Jupiter in Pisces with Venus, lagna lord strong, Moon exalted: true knowledge and wealth.", 6)
    add("21.13", 10, "BPHS 21.13", hl(10) == 11 and hl(11) == 1 and H["Venus"] == 10,
        "10th lord in the 11th, 11th lord in the lagna, Venus in the 10th: owner of gems.", 6)
    add("21.14", 10, "BPHS 21.14", x.ex(L10) and hl(10) in KT and (x.ja(L10, "Jupiter") or L10 == "Jupiter"),
        "10th lord exalted in a kendra or trine, joined or aspected by Jupiter: successful in work.", 6)
    add("21.15", 10, "BPHS 21.15", hl(10) == 1 and (H[L1] == 1) and H["Moon"] in KT,
        "10th lord in the lagna with the lagna lord, Moon in a kendra or trine: devoted to good work.", 6)
    s10 = x.sign(10)
    add("21.16", 10, "BPHS 21.16", H["Saturn"] == 10 and [q for q in SEVEN if x.with_("Saturn", q) and x.deb(q)]
        and [q for q in x.MAL if x.d9(q) == s10],
        "Saturn in the 10th with a debilitated planet, a malefic in the 10th sign's navamsa: the text says without work.", 6,
        "convention ours: 'the 10th navamsa with a malefic' read as a malefic whose navamsa is the 10th house's sign")
    add("21.17", 10, "BPHS 21.17", hl(10) == 8 and hl(8) == 10 and (x.mal_with_p(L10) or x.mal_with_p(L8)),
        "10th lord in the 8th, 8th lord in the 10th, with a malefic: given to hard kinds of work.", 6)
    add("21.18", 10, "BPHS 21.18", x.deb(L10) and x.mals_in(10) and x.mals_in(7),
        "10th lord debilitated, a malefic in the 10th and one in the 10th from the 10th: work impaired.", 6)
    add("21.19", 10, "BPHS 21.19", H["Moon"] == 10 and hfrom(S[RASHI_LORD[S["Moon"] - 1]], S["Moon"]) in (5, 9) and hl(1) in KENDRA,
        "Moon in the 10th, its sign lord in a trine from it, lagna lord in a kendra: good fame.", 6)
    add("21.20", 10, "BPHS 21.20", hl(11) == 10 and x.strong(L10) and x.asp_p(L10, "Jupiter"),
        "11th lord in the 10th, 10th lord strong and aspected by Jupiter: good fame.", 6)
    add("21.21", 10, "BPHS 21.21", hl(10) == 9 and hl(1) == 10 and H["Moon"] == 5,
        "10th lord in the 9th, lagna lord in the 10th, Moon in the 5th: a famous name.", 6)

    # ---- BPHS 22, the 11th
    add("22.2", 11, "BPHS 22.2", hl(11) == 11 or hl(11) in KT or x.ex(L11),
        "11th lord in the 11th, in a kendra or trine, or exalted: much gain.", 7)
    add("22.3", 11, "BPHS 22.3", hl(11) == 2 and hl(2) in KENDRA and (x.with_(L2, "Jupiter") or L2 == "Jupiter"),
        "11th lord in the 2nd, 2nd lord in a kendra with Jupiter: great gain.", 7)
    add("22.4", 11, "BPHS 22.4-5, 8", (hl(11) == 3 and x.ben_with_p(L11)) or (hl(11) in KT and x.ben_with_p(L11))
        or (hl(11) == 1 and hl(1) == 11),
        "11th lord in the 3rd or a kendra or trine with a benefic, or exchanged with the lagna lord across 1 and 11: "
        "gains (the ages in the text are not used).", 7)
    add("22.6", 11, "BPHS 22.6", H["Jupiter"] == 11 and H["Moon"] == 2 and H["Venus"] == 9,
        "Jupiter in the 11th, Moon in the 2nd, Venus in the 9th: very wealthy.", 7)
    add("22.7", 11, "BPHS 22.7", H["Jupiter"] == 9 and x.with_("Jupiter", "Mercury") and x.with_("Jupiter", "Moon"),
        "Jupiter in the 9th (11th from the 11th) with Mercury and the Moon: wealth, grain, gems.", 7)
    add("22.9", 11, "BPHS 22.9", hl(2) == 11 and hl(11) == 2, "2nd lord in the 11th and 11th lord in the 2nd: fortune rises after marriage.", 7)
    add("22.10", 11, "BPHS 22.10", hl(3) == 11 and hl(11) == 3, "3rd lord in the 11th and 11th lord in the 3rd: wealth through brothers.", 7)
    add("22.11", 11, "BPHS 22.11", (x.deb(L11) or x.comb(L11) or hl(11) in DUSTHANA) and x.mal_with_p(L11),
        "11th lord debilitated, combust or in 6/8/12, with a malefic: little gain even with great effort.", 7,
        "convention ours: 'with a malefic' applies to all three alternatives")

    # ---- BPHS 23, the 12th
    add("23.1", 12, "BPHS 23.1-2", x.ben_with_p(L12) and (x.own(L12) or x.ex(L12)) and x.bens_in(12),
        "12th lord with a benefic, in own sign or exalted, and a benefic in the 12th: money spent on good things.", 7)
    add("23.2", 12, "BPHS 23.2-4", L12 == "Moon" and hl(12) in (9, 11, 5) and (x.ex("Moon") or x.own("Moon") or x.own_nav("Moon")),
        "Moon as 12th lord in the 9th, 11th or 5th, exalted or in own sign or navamsa: fine house, bed, perfumes, pleasures.", 7)
    add("23.5a", 12, "BPHS 23.5-6", x.enemy_nav(L12) or x.deb_nav(L12) or hl(12) in (6, 8),
        "12th lord in an enemy's or debilitation navamsa, or in the 8th or 6th: worn down by expense, less happiness "
        "with the partner.", 7, "convention ours: 'the same lord' applied to the 12th lord in every chart, not only the Moon")
    add("23.5b", 12, "BPHS 23.5-6", hl(12) in KT, "12th lord in a kendra or trine: graced by a partner.", 10,
        "convention ours: as 23.5a")
    vis = sum(1 for p in x.S if 7 <= x.H[p] <= 12)
    add("23.8a", 12, "BPHS 23.8", vis >= 5, f"{vis} of nine planets in the visible half (houses 7-12): results tend to show openly.", 13,
        "convention ours: visible half = whole-sign houses 7-12; majority of the nine")
    add("23.8b", 12, "BPHS 23.8", vis <= 4, f"{9 - vis} of nine planets in the invisible half (houses 1-6): results tend to work out of view.", 13,
        "convention ours: as 23.8a")
    add("23.10", 12, "BPHS 23.10", x.bens_in(12) and x.ex(L12) and x.ben_with_p(L12) and [q for q in x.BEN if x.asp_p(L12, q)],
        "A benefic in the 12th, its lord exalted, joined and aspected by benefics: the text's liberation (moksha) pattern.", 3)
    add("23.11", 12, "BPHS 23.11", x.mal_with_p(L12) and x.mals_in(12) and x.mal_asp_h(12),
        "12th lord with a malefic, a malefic in the 12th, aspected by a malefic: travels from country to country.", 6)
    add("23.12", 12, "BPHS 23.12", RASHI_LORD[S[L12] - 1] in NAT_BEN_SIGN_LORDS and x.bens_in(12) and x.ben_asp_h(12),
        "12th lord in a benefic's sign, a benefic in the 12th, aspected by a benefic: moves about within the home country.", 6,
        "convention ours: a benefic's sign = a sign ruled by Jupiter, Venus, Mercury or the Moon")
    add("23.14", 12, "BPHS 23.14", hl(1) == 12 and hl(12) == 1 and (x.with_(L1, "Venus") or x.with_(L12, "Venus")),
        "Lagna lord in the 12th and 12th lord in the lagna with Venus: money spent on religious causes.", 7)
    return R


# ===================================================================================== 2. houses from significators
SIG_HOUSES = [  # planet, house from it, matter, verse
    ("Sun", 9, "father", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Moon", 4, "mother", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Mars", 3, "brothers and sisters", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Mercury", 6, "maternal uncle", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Jupiter", 5, "children", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Venus", 7, "spouse", "BPHS 32.22-24; BPHS 7.39-42; Phaladeepika 15.20-25"),
    ("Saturn", 8, "8th-house matters (BPHS 32.22-24's own word for this line is not used)", "BPHS 32.22-24; BPHS 7.39-42"),
]
SIG_EXTRA = [  # BPHS 7.39-42 additional houses
    ("Sun", 10, "work"), ("Sun", 11, "gains"),
    ("Moon", 1, "self"), ("Moon", 2, "wealth"), ("Moon", 11, "gains"), ("Moon", 9, "fortune"),
    ("Saturn", 12, "expense"),
]
SIG_PART = {"Sun": 9, "Moon": 9, "Mars": 9, "Mercury": 9, "Jupiter": 9, "Venus": 10, "Saturn": 13}


def _sig_row(x: _C, p, n, matter, src):
    s = sign_at(x.S[p], n)
    lord = RASHI_LORD[s - 1]
    return {"significator": p, "house_from_it": n, "matter": matter, "sign": RASHI_NAMES[s - 1], "sign_en": _en(s),
            "house_from_lagna": hfrom(s, x.lag), "occupants": [q for q in x.S if x.S[q] == s], "lord": lord,
            "lord_sign": RASHI_NAMES[x.S[lord] - 1], "lord_house_from_it": hfrom(x.S[lord], s),
            "lord_house_from_lagna": x.H[lord], "lord_dignity": x.dig(lord),
            "significator_strong": x.strong(p), "lord_strong": x.strong(lord),
            "all_strong": x.strong(p) and x.strong(lord),
            "source": src}


def significator_houses(x: _C):
    main = [_sig_row(x, p, n, m, src) for p, n, m, src in SIG_HOUSES]
    extra = [_sig_row(x, p, n, m, "BPHS 7.39-42") for p, n, m in SIG_EXTRA]
    return {"main": main, "extra": extra,
            "rule": "Phaladeepika 15.25: house, significator and house lord all strong - that house does well. "
                    "'Strong' here is this module's convention (exalted/moolatrikona/own, not combust); convention ours."}


# ===================================================================================== 3. fixed significators
def fixed_significators(x: _C):
    from engine.dashas_bphs import planet_stronger
    rows = []
    def row(rel, planet, how, src, conv=""):
        rows.append({"relation": rel, "planet": planet, "how": how, "sign": RASHI_NAMES[x.S[planet] - 1],
                     "house": x.H[planet], "dignity": x.dig(planet), "source": src, "convention": conv})
    conv_s = "convention ours: 'stronger' decided by engine.dashas_bphs.planet_stronger (PVR ch. 15 rules 1-4)"
    f = planet_stronger(x.c, "Sun", "Venus")
    row("father", f, "stronger of Sun and Venus", "BPHS 32.18-21", conv_s)
    m = planet_stronger(x.c, "Moon", "Mars")
    row("mother", m, "stronger of Moon and Mars", "BPHS 32.18-21", conv_s)
    for rel in ("sister", "wife's brother", "younger brother", "mother (also)"):
        row(rel, "Mars", "named in the verse", "BPHS 32.18-21")
    row("maternal relatives", "Mercury", "named in the verse", "BPHS 32.18-21")
    row("paternal grandfather", "Jupiter", "named in the verse", "BPHS 32.18-21")
    row("husband", "Venus", "named in the verse", "BPHS 32.18-21")
    return {"rows": rows,
            "not_coded": ["BPHS 32.18-21: the group for wife, parents, in-laws and maternal grandfather - the planet is not "
                          "named in the line as printed in the notes, so nothing is assigned",
                          "BPHS 32.18-21: Saturn's line names the sex of a child and is not used (guardrail)"]}


# ===================================================================================== 4. income and gains
BJ10_SOURCE = {"Sun": "the father", "Moon": "the mother", "Mars": "an opponent", "Mercury": "a friend",
               "Jupiter": "a brother", "Venus": "a woman", "Saturn": "a servant"}
BJ10_CALLING = {"Sun": "grasses and scents, gold, wool, medicines", "Moon": "farming, things from water, support of women",
                "Mars": "metals, fire, weapons, daring", "Mercury": "writing, calculation, poetry, crafts",
                "Jupiter": "the learned, temples and religious work, mines", "Venus": "gems, silver, cattle",
                "Saturn": "labour, carrying loads, manual crafts"}
JP15_CALLING = {"Sun": "medicines, wool, grasses, grain, gold, pearls; go-between work",
                "Moon": "trade in things from water, farming, music, support of a woman of rank, cloth",
                "Mars": "metals, disputes, fighting, fire, daring",
                "Mercury": "crafts, writing, texts, astrology and calculation, recitation, priestly work",
                "Jupiter": "service of the learned, teaching, law and ethics, religious instruction",
                "Venus": "gold, gems, horses, cattle, sweets and dairy, through a woman",
                "Saturn": "hard or manual work, woodcraft, carrying loads"}
JP15_MOON10 = {"Sun": "success in what is begun", "Mars": "daring", "Mercury": "learned", "Jupiter": "like a ruler",
               "Venus": "enjoys life", "Saturn": "worn by grief (the text's wording)"}
JP15_GAIN = {"Sun": "through relatives", "Moon": "the mother's side", "Mars": "brothers",
             "Mercury": "friends, employers, the learned, a maternal uncle", "Jupiter": "learning, good conduct, children",
             "Venus": "women, poetry, drama, music", "Saturn": "the work of servants"}


def income(x: _C):
    out = {"tenth_planets": [], "navamsa_lords": [], "moon_tenth": [], "eleventh": [], "notes": []}
    for ref_name, ref in (("lagna", x.lag), ("Moon", x.S["Moon"])):
        s10 = sign_at(ref, 10)
        for p in SEVEN:
            if x.S[p] != s10: continue
            side = ("one's own side" if (x.own(p) or x.ex(p)) else "a friend's side" if x.friend(p)
                    else "an opponent's side" if x.enemy(p) or x.deb(p) else "a neutral side")
            out["tenth_planets"].append({"from": ref_name, "planet": p, "source_of_money": BJ10_SOURCE[p],
                                         "side_by_sign": side, "source": "Brihat Jataka 10.1, 10.4; Jataka Parijata 15.43",
                                         "convention": "convention ours: neutral and debilitated signs placed with 'neutral' and "
                                                       "'opponent' - BJ 10.4 names only friend, enemy and own"})
    for ref_name, ref in (("lagna", x.lag), ("Moon", x.S["Moon"]), ("Sun", x.S["Sun"])):
        l10 = RASHI_LORD[sign_at(ref, 10) - 1]
        nl = RASHI_LORD[x.d9(l10) - 1]
        out["navamsa_lords"].append({"from": ref_name, "tenth_lord": l10, "navamsa_sign": RASHI_NAMES[x.d9(l10) - 1],
                                     "navamsa_lord": nl, "bj_calling": BJ10_CALLING[nl], "jp_calling": JP15_CALLING[nl],
                                     "source": "Brihat Jataka 10.1-3; Jataka Parijata 15.43-50"})
    try:
        from engine.dashas_bphs import sign_stronger
        st = sign_stronger(x.c, x.lag, x.S["Moon"])
        out["jp_stronger_of_lagna_moon"] = {"sign": RASHI_NAMES[st - 1], "from": "lagna" if st == x.lag else "Moon",
                                            "source": "Jataka Parijata 15.43",
                                            "convention": "convention ours: 'stronger' by engine.dashas_bphs.sign_stronger (PVR ch. 15)"}
    except Exception:                                   # pragma: no cover - helper missing
        out["jp_stronger_of_lagna_moon"] = None
    if x.ex("Sun") and x.strong("Sun"):
        out["notes"].append({"text": "Sun exalted and strong: money by one's own strength.", "source": "Brihat Jataka 10.4"})
    sb = [p for p in x.BEN if p in SEVEN and x.H[p] in (1, 2, 11) and x.strong(p)]
    if sb:
        out["notes"].append({"text": f"Strong benefics ({', '.join(sb)}) in the lagna, 2nd or 11th: money in many ways.",
                             "source": "Brihat Jataka 10.4"})
    s10m = sign_at(x.S["Moon"], 10)
    for p in SEVEN:
        if p != "Moon" and x.S[p] == s10m:
            out["moon_tenth"].append({"planet": p, "meaning": JP15_MOON10[p], "source": "Jataka Parijata 15.52-58"})
    s11 = x.sign(11)
    for p in SEVEN:
        if x.S[p] != s11: continue
        out["eleventh"].append({"planet": p, "gain_through": JP15_GAIN[p], "fully_strong": x.strong(p),
                                "kind": "clean money (benefic)" if x.ben(p) else "money by harder means (malefic; the text's word is harsher)",
                                "source": "Jataka Parijata 15.66-70"})
    if x.mals_in(11) and x.hl(11) in KT:
        out["notes"].append({"text": "11th lord in a kendra or trine: wealthy even with a malefic in the 11th.",
                             "source": "Jataka Parijata 15.71"})
    nodes11 = [p for p in NODES if x.S[p] == s11]
    if nodes11:
        out["notes"].append({"text": f"{', '.join(nodes11)} in the 11th: not listed in JP 15.66-70 - no source of gain stated.",
                             "source": "Jataka Parijata 15.66-70"})
    return out


# ===================================================================================== 5. appearance pointers
SIGN_FORM = {  # BPHS 4.6-24 body and colour words from the notes' table
    1: "red, large body", 2: "white, long", 3: "green, even body", 4: "pale red, stout", 5: "pale, large body",
    6: "medium body", 7: "dark, medium body", 8: "small body, tawny", 9: "tawny, even body", 10: "variegated, large body",
    11: "brown, medium body", 12: "medium body"}
PLANET_FORM = {  # BPHS 3.23-30 physical words only; colour from 3.16-17
    "Sun": "honey-coloured eyes, square build, sparse hair; colour dark red",
    "Moon": "round body; colour fair",
    "Mars": "slim waist, red eyes; colour red, not tall",
    "Mercury": "fine body; colour dark green like durva grass",
    "Jupiter": "large body, tawny hair and eyes; colour fair",
    "Venus": "handsome, fine eyes, curly hair; colour dusky",
    "Saturn": "lean and tall, tawny eyes, large teeth, coarse hair; colour dark",
    "Rahu": "smoky, dark in body", "Ketu": "like Rahu: smoky, dark in body"}
MAHAPURUSHA = {  # BPHS 75.3-22 physical words only
    "Mars": ("Ruchaka", "BPHS 75.3-7", "long face, fine brows, dark hair, ruddy-dark"),
    "Mercury": ("Bhadra", "BPHS 75.8-12", "broad chest, long arms, square build, fine feet and beard"),
    "Jupiter": ("Hamsa", "BPHS 75.13-16", "fair, fine face, high nose, honey-coloured eyes, red nails, full cheeks, round head, fine feet"),
    "Venus": ("Malavya", "BPHS 75.17-19", "even lips, slim waist, moon-like lustre, neither short nor very tall, even clean teeth, long arms"),
    "Saturn": ("Shasha", "BPHS 75.20-22", "small teeth and face, not short, lean belly, slim middle, fine shanks"),
}


def appearance(x: _C):
    L1 = x.L[1]; ms = x.S["Moon"]
    rows = [
        {"pointer": "the lagna is read for body and appearance", "words": "", "source": "BPHS 11.2"},
        {"pointer": f"lagna sign {RASHI_NAMES[x.lag - 1]} ({_en(x.lag)})", "words": SIGN_FORM[x.lag], "source": "BPHS 4.6-24"},
        {"pointer": f"lagna lord {L1}", "words": PLANET_FORM[L1], "source": "BPHS 3.16-17, 3.23-30",
         "convention": "convention ours: the lagna lord's own form words are used as a pointer"},
    ]
    for p in x.occ(1):
        rows.append({"pointer": f"{p} in the lagna", "words": PLANET_FORM[p], "source": "BPHS 3.16-17, 3.23-30"})
    if x.bens_in(1):
        rows.append({"pointer": "benefic in the lagna", "words": "good-looking", "source": "BPHS 12.4"})
    rows.append({"pointer": f"Moon sign {RASHI_NAMES[ms - 1]} ({_en(ms)})", "words": SIGN_FORM[ms],
                 "source": "Brihat Jataka 17 (Moon in each sign: sketch in the text, not in the notes); BJ 18.20; BPHS 4.6-24",
                 "convention": "convention ours: BPHS 4 sign words used for the Moon sign, as BJ 18.20 joins lagna and Moon signs"})
    rows.append({"pointer": "planets in their signs", "words": "", "source": "Brihat Jataka 18 (planets in each sign); "
                 "the notes keep no words for it - reference only"})
    for p, (name, src, words) in MAHAPURUSHA.items():
        if x.H[p] in KENDRA and (x.own(p) or x.ex(p)):
            rows.append({"pointer": f"{name} ({p} in own or exalted sign in a kendra)", "words": words,
                         "source": f"BPHS 75.1-2; {src}",
                         "convention": "convention ours: the 'strong' condition of 75.1-2 is not tested beyond the sign"})
    return rows


# ===================================================================================== 6. women's-chart verses
def womens(x: _C):
    R = []
    def add(rid, src, cond, meaning, conv=""):
        R.append({"id": "BH." + rid, "source": src, "present": bool(cond), "meaning": meaning, "convention": conv})
    lag_even, moon_even = x.lag % 2 == 0, x.S["Moon"] % 2 == 0
    ben_on = x.ben_asp_h(1) or [q for q in x.BEN if x.asp_p("Moon", q)]
    add("W.80.5a", "BPHS 80.5-7; Brihat Jataka 24.2", lag_even and moon_even,
        "Lagna and Moon in even signs: womanly in form" + ("; benefic aspect: good-looking." if ben_on else "."))
    add("W.80.5b", "BPHS 80.5-7; Brihat Jataka 24.2", not lag_even and not moon_even, "Lagna and Moon in odd signs: manly in form.")
    add("W.80.5c", "BPHS 80.5-7", lag_even != moon_even, "Lagna and Moon in signs of different kind: mixed form.",
        "convention ours: the verse's 'stronger of lagna and Moon decides' is not resolved here")
    s7 = x.sign(7)
    add("W.80.17a", "BPHS 80.17; Brihat Jataka 24.8", not x.occ(7) and not x.ben_asp_h(7),
        "7th empty and without benefic aspect: the text rates the husband's standing as modest.")
    add("W.80.17b", "BPHS 80.17; Brihat Jataka 24.8", s7 in MOVABLE, "7th in a movable sign: the husband lives or travels away from home.")
    add("W.BJ24.8", "Brihat Jataka 24.8", x.S["Saturn"] == s7 and x.mal_asp_h(7) and [q for q in x.MAL if x.asp_p("Saturn", q)],
        "Saturn in the 7th under malefic aspect: a pointer to a late marriage.")
    nav7 = varga_rashi((x.c["lagna"]["lon"] + 180) % 360, 9)
    add("W.80.35", "BPHS 80.35", RASHI_LORD[nav7 - 1] in NAT_BEN_SIGN_LORDS,
        f"Benefic navamsa on the 7th ({RASHI_NAMES[nav7 - 1]}): fortunate, dear to her husband.",
        "convention ours: 7th navamsa = navamsa of lagna + 180 degrees; benefic = ruled by Jupiter, Venus, Mercury or the Moon")
    occ1 = set(x.occ(1))
    add("W.80.36", "BPHS 80.36", x.lag in (3, 6) and {"Moon", "Venus"} <= occ1, "Lagna in a sign of Mercury with the Moon and Venus: every comfort in her father's house.")
    add("W.80.37a", "BPHS 80.37", {"Moon", "Mercury", "Venus"} <= occ1, "Moon, Mercury and Venus in the lagna: many comforts and good qualities.")
    add("W.80.37b", "BPHS 80.37", "Jupiter" in occ1, "Jupiter in the lagna: wealth and happiness.")
    four = ("Mars", "Mercury", "Jupiter", "Venus")
    add("W.80.52", "BPHS 80.52; Brihat Jataka 24.15", lag_even and all(x.strong(p) for p in four),
        "Mars, Mercury, Jupiter and Venus strong with an even sign rising: skilled in many sciences, a speaker on the highest knowledge.")
    m7 = [p for p in x.occ(7) if x.mal(p)]
    add("W.80.53", "BPHS 80.53; Brihat Jataka 24.16", m7 and x.occ(9),
        f"A malefic in the 7th ({', '.join(m7)}) and a planet in the 9th: an inclination to renunciation of that malefic's order.")
    add("W.BJ24.13a", "Brihat Jataka 24.13", {"Moon", "Venus"} <= occ1, "Moon and Venus rising: fond of comfort.",
        "convention ours: 'rising' = in the lagna sign")
    add("W.BJ24.13b", "Brihat Jataka 24.13", {"Mercury", "Moon"} <= occ1, "Mercury and Moon rising: skilled in arts, happy.")
    add("W.BJ24.13c", "Brihat Jataka 24.13", {"Venus", "Mercury"} <= occ1, "Venus and Mercury rising: lovely, fortunate, skilled in arts.")
    add("W.BJ24.13d", "Brihat Jataka 24.13", {"Mercury", "Jupiter", "Venus"} <= occ1, "All three benefics rising: much wealth and comfort.")
    return R


# ===================================================================================== 7. Moon caution degree
JP157 = {1: 8, 2: 25, 3: 22, 4: 22, 5: 21, 6: 1, 7: 4, 8: 23, 9: 18, 10: 20, 11: 20, 12: 10}


def moon_caution(x: _C):
    s = x.S["Moon"]; d = x.P["Moon"].get("deg", x.P["Moon"]["lon"] % 30)
    ref = JP157[s]
    return {"sign": RASHI_NAMES[s - 1], "moon_deg": round(d, 2), "listed_deg": ref, "flag": abs(d - ref) <= 1.0,
            "label": "a classical caution degree", "source": "Jataka Parijata 1.57",
            "convention": "convention ours: within 1 degree of the listed whole degree; internal flag only"}


# ===================================================================================== exclusions (verse list)
EXCLUDED = [
    ("BPHS 11.3-13 (partly)", "house lists that include length-of-life and parents' end wording - house meanings only"),
    ("BPHS 12.2", "health wording"), ("BPHS 12.5 (part)", "span-of-years wording dropped, the rest is coded"),
    ("BPHS 12.8", "circumstance of birth (cord) - not used"), ("BPHS 12.9", "twins - number of children"),
    ("BPHS 12.10-11", "unclear verse [?] in the notes"), ("BPHS 12.12-15", "marks and wounds - health wording"),
    ("BPHS 13.11", "needs the Paravata division grade (Vimshopaka not computed)"), ("BPHS 13.12", "eyesight - health wording"),
    ("BPHS 13.13", "moral label and health wording"),
    ("BPHS 14.3, 14.5, 14.7-8, 14.14", "harm to siblings - loss wording"), ("BPHS 14.9-12", "sibling counts the notes call not usable"),
    ("BPHS 15.6", "length of life of the mother"), ("BPHS 15.9", "health wording"),
    ("BPHS 16.2 (second half), 16.3-8", "number of children and fertility wording"),
    ("BPHS 16.10", "same as 12.10 - unclear"), ("BPHS 16.12-13", "number and sex of children"),
    ("BPHS 16.14-15", "parentage verses - never used"), ("BPHS 16.17", "moral label on a child"),
    ("BPHS 16.21-32", "loss and number of children"),
    ("BPHS 17.2-25, 17.27-28", "wounds, health wording, and a child's enmity (sex of child)"),
    ("BPHS 18.2, 18.5 (part)", "health wording on the partner"), ("BPHS 18.3", "desire label; Venus-with-malefic is spouse-loss wording"),
    ("BPHS 18.7-9, 18.12-14", "sexual and caste wording"), ("BPHS 18.11-12", "moral label on the partner"),
    ("BPHS 18.15 (part)", "children wording dropped"), ("BPHS 18.17", "spouse-loss wording"),
    ("BPHS 18.35-39, 18.42", "spouse-loss wording"),
    ("BPHS 19.1-15", "length of life - the whole chapter"),
    ("BPHS 20.5", "length of life of the father"), ("BPHS 20.13-25", "father's end at stated ages"),
    ("BPHS 21.7", "moral wording"), ("BPHS 23.9", "religious after-state statement"), ("BPHS 23.13", "moral label"),
    ("BPHS 32.18-21 (Saturn)", "names the sex of a child"), ("BPHS 32.22-24 (Saturn's word)", "the 8th-from-Saturn word is not used"),
    ("BPHS 3.23-30 (humours, temperament)", "temperament and humour words - only physical words kept"),
    ("BPHS 75.3-22 (spans, regions, end)", "span-of-years and end wording; one moral phrase"),
    ("BPHS 80.5-7 (part)", "conduct and temper labels and the health word"), ("BPHS 80.8-16", "moral labels by thirtieth-part"),
    ("BPHS 80.17 (Mercury and Saturn)", "wording not used"), ("BPHS 80.18-21", "separation, attachment and spouse-loss wording"),
    ("BPHS 80.35 (first half)", "medical wording"), ("BPHS 80.37 (part)", "children word dropped"),
    ("Brihat Jataka 24.2 (part)", "conduct labels"), ("Brihat Jataka 24.3-7", "moral labels by thirtieth-part"),
    ("Brihat Jataka 24.8 (Mercury-Saturn, Sun, Mars)", "impotence, separation and spouse-loss wording"),
    ("Brihat Jataka 24.13 (part)", "the 'jealous' and 'virtuous' labels dropped"),
    ("Brihat Jataka 24.15 (first half)", "manner label"),
    ("Jataka Parijata 1.57 (consequence)", "only the degree list is used, as an internal flag"),
]


# ===================================================================================== public interface
def _sex(chart, sex):
    s = sex or chart.get("sex") or (chart.get("input") or {}).get("sex")
    if not s: return None
    s = str(s).strip().lower()
    return "F" if s in ("f", "female", "woman", "w") else "M" if s in ("m", "male", "man") else None


def analyse(chart, sex=None):
    x = _C(chart)
    rules = _house_rules(x)
    sx = _sex(chart, sex)
    return {
        "house_combinations": {"present": [r for r in rules if r["present"]], "checked": len(rules),
                               "absent_ids": [r["id"] for r in rules if not r["present"]]},
        "significator_houses": significator_houses(x),
        "fixed_significators": fixed_significators(x),
        "income": income(x),
        "appearance": appearance(x),
        "womens": {"sex": sx, "applies": sx == "F", "note": "BPHS 80.2-4: results for women as for men; these verses add to them. "
                   "Read only for a woman's chart.", "present": [r for r in womens(x) if r["present"]],
                   "checked": len(womens(x))},
        "moon_caution": moon_caution(x),
        "conventions": CONV_GENERAL,
        "excluded": [{"verse": v, "why": w} for v, w in EXCLUDED],
    }


def findings(chart, sex=None):
    a = analyse(chart, sex)
    out = []
    def f(i, part, text):
        out.append({"id": i, "part": part, "weight": "note", "text": text, "rule": "bphs_houses"})
    for r in a["house_combinations"]["present"]:
        f(r["id"], r["part"], f"House {r['house']}: {r['meaning']} ({r['source']})")
    for r in a["significator_houses"]["main"]:
        occ = ", ".join(r["occupants"]) or "empty"
        f(f"BH.SIG.{r['significator']}", SIG_PART[r["significator"]],
          f"{r['matter'][0].upper() + r['matter'][1:]} read from {r['significator']}: house {r['house_from_it']} from it is {r['sign_en']} "
          f"(house {r['house_from_lagna']} from the lagna, {occ}); its lord {r['lord']} sits {r['lord_house_from_it']} from it, "
          f"{r['lord_dignity'].lower()}" + ("; significator and lord both strong" if r["all_strong"] else "")
          + f" ({r['source']})")
    for r in a["fixed_significators"]["rows"][:2]:
        f(f"BH.FIX.{r['relation']}", 9, f"Fixed significator of the {r['relation']}: {r['planet']} ({r['how']}), in "
          f"{r['sign']}, house {r['house']}, {r['dignity'].lower()} ({r['source']}; stronger by PVR ch. 15 - convention ours)")
    inc = a["income"]
    for r in inc["tenth_planets"]:
        f(f"BH.INC.{r['from']}.{r['planet']}", 6, f"{r['planet']} in the 10th from the {r['from']}: money comes through "
          f"{r['source_of_money']}, from {r['side_by_sign']} ({r['source']})")
    for r in inc["navamsa_lords"]:
        f(f"BH.CALL.{r['from']}", 6, f"Calling from the {r['from']}: the 10th lord {r['tenth_lord']} is in the navamsa of "
          f"{r['navamsa_lord']} - {r['jp_calling']} ({r['source']})")
    for r in inc["moon_tenth"]:
        f(f"BH.M10.{r['planet']}", 6, f"{r['planet']} in the 10th from the Moon: {r['meaning']} ({r['source']})")
    for r in inc["eleventh"]:
        f(f"BH.GAIN.{r['planet']}", 7, f"{r['planet']} in the 11th: gains through {r['gain_through']}; {r['kind']}"
          + ("" if r["fully_strong"] else "; not fully strong, so the text's full result is reduced") + f" ({r['source']})")
    for i, n in enumerate(inc["notes"]):
        f(f"BH.INCN.{i + 1}", 7, f"{n['text']} ({n['source']})")
    ap = [r for r in a["appearance"] if r["words"]]
    if ap:
        f("BH.LOOK", 3, "Appearance pointers: " + "; ".join(f"{r['pointer']} - {r['words']} ({r['source']})" for r in ap))
    if a["womens"]["applies"]:
        for r in a["womens"]["present"]:
            f(r["id"], 10, f"{r['meaning']} ({r['source']})")
    return out


def _yn(b): return "yes" if b else "no"


def markdown(chart, sex=None):
    a = analyse(chart, sex)
    L = ["\n## 21. House chapters, significator houses and fixed significators (built 7 Dec 2026)\n",
         f"Conventions: {CONV_GENERAL}. Verses whose wording is about length of life, health, children's number or sex, "
         "spouse loss or moral labels are not coded (list at the end).\n",
         f"### 21a. House-chapter combinations present (BPHS ch. 12-23): {len(a['house_combinations']['present'])} of "
         f"{a['house_combinations']['checked']} checked\n",
         "| Id | House | Meaning | Verse | Note |", "|---|---|---|---|---|"]
    for r in a["house_combinations"]["present"]:
        L.append(f"| {r['id']} | {r['house']} | {r['meaning']} | {r['source']} | {r['convention']} |")
    L += ["", "### 21b. Houses read from their significator (BPHS 32.22-24, 7.39-42; Phaladeepika 15.20-25)\n",
          "| Matter | From | House from it | Sign | = house from lagna | Occupants | Lord | Lord sits (from it / from lagna) | Lord dignity | Both strong | Verse |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    sh = a["significator_houses"]
    for r in sh["main"] + sh["extra"]:
        L.append(f"| {r['matter']} | {r['significator']} | {r['house_from_it']} | {r['sign_en']} | {r['house_from_lagna']} | "
                 f"{', '.join(r['occupants']) or '-'} | {r['lord']} | {r['lord_house_from_it']} / {r['lord_house_from_lagna']} | "
                 f"{r['lord_dignity']} | {_yn(r['all_strong'])} | {r['source']} |")
    L += ["", f"Rule: {sh['rule']}", "", "### 21c. Fixed significators (BPHS 32.18-21)\n",
          "| Relation | Planet | How chosen | Sign | House | Dignity | Verse |", "|---|---|---|---|---|---|---|"]
    fx = a["fixed_significators"]
    for r in fx["rows"]:
        L.append(f"| {r['relation']} | {r['planet']} | {r['how']} | {r['sign']} | {r['house']} | {r['dignity']} | "
                 f"{r['source']}{' - ' + r['convention'] if r['convention'] else ''} |")
    L += [f"- Not coded: {n}" for n in fx["not_coded"]]
    inc = a["income"]
    L += ["", "### 21d. Source of income and gains (Brihat Jataka 10; Jataka Parijata 15.43-71)\n",
          "| Item | Reading | Verse |", "|---|---|---|"]
    for r in inc["tenth_planets"]:
        L.append(f"| {r['planet']} in the 10th from the {r['from']} | money through {r['source_of_money']}, from {r['side_by_sign']} | {r['source']} ({r['convention']}) |")
    if not inc["tenth_planets"]:
        L.append("| 10th from lagna and from Moon | no planet there - BJ 10.1's first test is silent | Brihat Jataka 10.1 |")
    for r in inc["navamsa_lords"]:
        L.append(f"| 10th lord from the {r['from']} ({r['tenth_lord']}) in {r['navamsa_sign']} navamsa, lord {r['navamsa_lord']} | "
                 f"BJ: {r['bj_calling']}; JP: {r['jp_calling']} | {r['source']} |")
    st = inc.get("jp_stronger_of_lagna_moon")
    if st:
        L.append(f"| Stronger of lagna and Moon | {st['sign']} ({st['from']}) - use its row first | {st['source']} ({st['convention']}) |")
    for r in inc["moon_tenth"]:
        L.append(f"| {r['planet']} in the 10th from the Moon | {r['meaning']} | {r['source']} |")
    for r in inc["eleventh"]:
        L.append(f"| {r['planet']} in the 11th | gains through {r['gain_through']}; {r['kind']}; fully strong: {_yn(r['fully_strong'])} | {r['source']} |")
    for n in inc["notes"]:
        L.append(f"| note | {n['text']} | {n['source']} |")
    L += ["", "### 21e. Physical appearance pointers\n", "| Pointer | Words in the notes | Verse |", "|---|---|---|"]
    for r in a["appearance"]:
        L.append(f"| {r['pointer']} | {r['words'] or '-'} | {r['source']}{' (' + r['convention'] + ')' if r.get('convention') else ''} |")
    w = a["womens"]
    L += ["", "### 21f. Women's-chart verses (BPHS 80; Brihat Jataka 24)\n"]
    if w["sex"] == "M":
        L.append("Not applied: the chart is marked male (BPHS 80.2-4).")
    else:
        if w["sex"] is None:
            L.append("Sex not given: shown for reference; read only if the native is a woman (BPHS 80.2-4).\n")
        L += ["| Id | Reading | Verse | Note |", "|---|---|---|---|"]
        for r in w["present"]:
            L.append(f"| {r['id']} | {r['meaning']} | {r['source']} | {r['convention']} |")
        if not w["present"]:
            L.append(f"| - | none of the {w['checked']} checked verses apply | BPHS 80; BJ 24 | |")
    mc = a["moon_caution"]
    L += ["", "### 21g. Internal flag\n",
          f"- Natal Moon {mc['moon_deg']} deg in {mc['sign']}; listed degree {mc['listed_deg']}: "
          + ("on a classical caution degree (internal flag only, not for the reading)" if mc["flag"] else "not on the classical caution degree")
          + f" ({mc['source']}; {mc['convention']}).",
          "", "### 21h. Verses not coded (guardrails or unclear)\n"]
    L += [f"- {e['verse']}: {e['why']}" for e in a["excluded"]]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(); [ap.add_argument(k) for k in ("date", "time")]
    ap.add_argument("lat", type=float); ap.add_argument("lon", type=float); ap.add_argument("tz")
    ap.add_argument("--sex", default=None)
    a = ap.parse_args(argv)
    print(markdown(build_chart(a.date, a.time, a.lat, a.lon, a.tz), sex=a.sex))


if __name__ == "__main__":
    main()
