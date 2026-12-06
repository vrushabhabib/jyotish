"""Checks for engine/bphs_houses.py (built 7 Dec 2026): one synthetic chart per rule family, the reference chart,
and the guardrail on output wording."""
import json
import re

from engine.chart import build_chart, dignity, varga_rashi, RASHI_LORD
from engine import bphs_houses as B
from engine.dashas_bphs import planet_stronger

ORDER = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
# default spread (sign, degree) for planets a test does not place
DEFAULT = {"Sun": (11, 5), "Moon": (11, 25), "Mars": (6, 12), "Mercury": (12, 2), "Jupiter": (5, 14),
           "Venus": (3, 20), "Saturn": (8, 3), "Rahu": (6, 17)}


def fake(lagna, lagna_deg=15.0, combust=(), **pos):
    """Minimal chart dict with the keys the module reads. pos: Planet=(sign, deg)."""
    p = dict(DEFAULT); p.update(pos)
    r_s, r_d = p["Rahu"]
    p["Ketu"] = ((r_s + 5) % 12 + 1, r_d)
    planets = {}
    for n in ORDER:
        s, d = p[n]
        lon = (s - 1) * 30 + d
        planets[n] = {"lon": lon, "rashi": s, "deg": d, "bhava": (s - lagna) % 12 + 1,
                      "dignity": dignity(n, lon) if n not in ("Rahu", "Ketu") else "Neutral sign",
                      "combust": n in combust, "D9": varga_rashi(lon, 9)}
    bhavas = {}
    for h in range(1, 13):
        r = (lagna - 1 + h - 1) % 12 + 1
        bhavas[h] = {"rashi": r, "lord": RASHI_LORD[r - 1], "occupants": [n for n in ORDER if planets[n]["rashi"] == r]}
    for h in bhavas:
        bhavas[h]["lord_in_bhava"] = planets[bhavas[h]["lord"]]["bhava"]
    return {"lagna": {"lon": (lagna - 1) * 30 + lagna_deg, "rashi": lagna}, "planets": planets, "bhavas": bhavas,
            "moon_rashi": planets["Moon"]["rashi"], "input": {}}


def present(chart):
    return {r["id"] for r in B.analyse(chart)["house_combinations"]["present"]}


REF = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')


# ---------------------------------------------------------------- house chapters, one family per chapter
def test_ch12_lagna():
    c = fake(1, Mars=(4, 10), Jupiter=(1, 10))            # Aries rising, Jupiter in it, lagna lord in the 4th
    ids = present(c)
    assert {"BH.12.1a", "BH.12.4a", "BH.12.4c", "BH.12.5"} <= ids
    assert "BH.12.4b" not in ids


def test_ch13_second():
    ids = present(fake(1, Venus=(7, 10)))                  # 2nd lord Venus own sign in the 7th
    assert {"BH.13.1a", "BH.13.10"} <= ids
    assert "BH.13.1b" not in ids
    assert "BH.13.3" in present(fake(8, Jupiter=(9, 10)))   # Scorpio rising, Jupiter 2nd lord in the 2nd


def test_ch14_third():
    c = fake(1, Mars=(3, 5), Mercury=(3, 10), Moon=(3, 20), Jupiter=(9, 10), Sun=(1, 10), Saturn=(2, 20), Venus=(2, 10))
    ids = present(c)
    assert "BH.14.2" in ids                                   # 3rd lord Mercury with Mars in the 3rd
    assert "BH.14.13a" in ids                                 # Moon in the 3rd aspected only by Jupiter


def test_ch15_fourth():
    assert "BH.15.3" in present(fake(1, Moon=(2, 10)))        # 4th lord Moon exalted
    c = fake(1, Sun=(4, 10), Saturn=(4, 20), Moon=(9, 10), Mars=(11, 10))
    assert "BH.15.8" in present(c)


def test_ch16_fifth_and_17_money():
    assert "BH.16.1" in present(fake(1, Mars=(5, 5), Sun=(5, 15)))
    assert "BH.17.26" in present(fake(1, Saturn=(6, 10), Mercury=(11, 10)))


def test_ch18_seventh():
    assert "BH.18.1" in present(fake(1, Venus=(7, 10)))
    c = fake(5, Mars=(11, 5), Venus=(11, 10), Saturn=(11, 20), Sun=(12, 10))   # Leo rising
    assert "BH.18.20" in present(c)
    assert "BH.18.16" in present(c)


def test_ch20_ninth():
    assert "BH.20.1" in present(fake(1, Jupiter=(9, 20)))
    assert "BH.20.27" in present(fake(2, Jupiter=(10, 10), Saturn=(11, 10)))   # Taurus rising


def test_ch21_tenth():
    c = fake(1, Saturn=(7, 20), Jupiter=(11, 10))             # 10th lord Saturn exalted in the 7th, Jupiter aspects
    ids = present(c)
    assert {"BH.21.2", "BH.21.14"} <= ids
    assert "BH.21.3a" not in ids


def test_ch22_eleventh():
    assert "BH.22.2" in present(fake(1, Saturn=(11, 10)))
    assert "BH.22.9" in present(fake(1, Venus=(11, 10), Saturn=(2, 10)))


def test_ch23_twelfth():
    assert "BH.23.1" in present(fake(1, Jupiter=(12, 10), Venus=(12, 20)))
    c = fake(3, Venus=(12, 20), Mercury=(12, 5), Jupiter=(4, 10), Moon=(2, 15), Sun=(1, 10), Mars=(6, 5), Saturn=(7, 3), Rahu=(5, 17))
    assert "BH.23.10" in present(c)


# ---------------------------------------------------------------- the other families
def test_significator_houses():
    c = fake(1, Sun=(1, 10), Jupiter=(9, 10))
    rows = {r["significator"]: r for r in B.analyse(c)["significator_houses"]["main"]}
    sun = rows["Sun"]
    assert sun["sign_en"] == "Sagittarius" and sun["lord"] == "Jupiter" and "Jupiter" in sun["occupants"]
    assert sun["lord_house_from_it"] == 1 and sun["house_from_lagna"] == 9
    assert rows["Venus"]["house_from_it"] == 7 and rows["Moon"]["house_from_it"] == 4
    assert all(r["source"].startswith("BPHS 32.22-24") for r in rows.values())


def test_fixed_significators():
    for c in (REF, fake(1), fake(4, Sun=(1, 10), Venus=(12, 27))):
        rows = {r["relation"]: r for r in B.analyse(c)["fixed_significators"]["rows"]}
        assert rows["father"]["planet"] == planet_stronger(c, "Sun", "Venus")
        assert rows["mother"]["planet"] == planet_stronger(c, "Moon", "Mars")
        assert rows["husband"]["planet"] == "Venus" and rows["maternal relatives"]["planet"] == "Mercury"


def test_income_and_gains():
    c = fake(1, Moon=(1, 20), Sun=(10, 10), Jupiter=(11, 10))
    inc = B.analyse(c)["income"]
    t = {(r["from"], r["planet"]): r for r in inc["tenth_planets"]}
    assert t[("lagna", "Sun")]["source_of_money"] == "the father"          # Sun 10th from lagna and from Moon
    assert t[("Moon", "Sun")]["side_by_sign"] == "an opponent's side"      # Sun in Capricorn, an enemy's sign
    assert [r["planet"] for r in inc["eleventh"]] == ["Jupiter"]
    assert inc["eleventh"][0]["gain_through"].startswith("learning")
    assert [r["planet"] for r in inc["moon_tenth"]] == ["Sun"]
    assert len(inc["navamsa_lords"]) == 3


def test_appearance_pointers():
    rows = B.analyse(fake(1, Mars=(10, 20)))["appearance"]               # Mars exalted in the 10th: Ruchaka
    assert any(r["pointer"].startswith("Ruchaka") and "long face" in r["words"] for r in rows)
    assert any(r["source"] == "BPHS 11.2" for r in rows)
    assert all(r["source"] for r in rows)


def test_womens_verses():
    c = fake(2, Moon=(4, 10), Sun=(1, 10))                                 # Taurus rising, Moon in Cancer
    w = B.analyse(c, sex="F")["womens"]
    assert w["applies"] and "BH.W.80.5a" in {r["id"] for r in w["present"]}
    assert any(f["id"].startswith("BH.W.") for f in B.findings(c, sex="F"))
    assert not any(f["id"].startswith("BH.W.") for f in B.findings(c, sex="M"))
    assert not any(f["id"].startswith("BH.W.") for f in B.findings(c))


def test_moon_caution_degree():
    assert B.analyse(fake(1, Moon=(1, 8.5)))["moon_caution"]["flag"] is True
    assert B.analyse(fake(1, Moon=(1, 12.0)))["moon_caution"]["flag"] is False
    assert B.analyse(fake(1, Moon=(6, 0.4)))["moon_caution"]["flag"] is True       # Virgo 1


# ---------------------------------------------------------------- reference chart, interface, guardrails
def test_reference_chart():
    a = B.analyse(REF)
    ids = {r["id"] for r in a["house_combinations"]["present"]}
    assert {"BH.13.4", "BH.21.2", "BH.23.1"} <= ids                     # Capricorn rising, Saturn in the 11th
    assert a["house_combinations"]["checked"] > 100
    assert all(r["source"] for r in a["house_combinations"]["present"])
    assert a["moon_caution"]["flag"] is False
    md = B.markdown(REF)
    assert md.startswith("\n## 21. House chapters, significator houses and fixed significators (built 7 Dec 2026)\n")
    for f in B.findings(REF):
        assert f["id"].startswith("BH.") and 1 <= f["part"] <= 13 and f["weight"] == "note" and f["rule"] == "bphs_houses"
    assert len({f["id"] for f in B.findings(REF)}) == len(B.findings(REF))


def test_every_rule_has_verse_and_ids_unique():
    rules = B._house_rules(B._C(REF))
    assert len({r["id"] for r in rules}) == len(rules)
    for r in rules:
        assert re.match(r"^BPHS \d+\.\d", r["source"]) and 12 <= r["chapter"] <= 23
        assert not r["convention"] or r["convention"].startswith("convention ours")
    assert all(e["verse"] and e["why"] for e in B.analyse(REF)["excluded"])


BANNED_SUB = re.compile(r"death|widow|illness|disease|miscarriage|daughters", re.I)
BANNED_WORD = re.compile(r"\b(die|dies|died|dying|sons)\b", re.I)


def test_no_banned_wording():
    charts = [REF, build_chart('1990-07-15', '14:10', 28.61, 77.21, 'Asia/Kolkata'),
              build_chart('1975-11-30', '23:45', 19.07, 72.88, 'Asia/Kolkata'),
              fake(1, Mars=(4, 10), Jupiter=(1, 10)), fake(5, Mars=(11, 5), Venus=(11, 10), Saturn=(11, 20), Sun=(12, 10)),
              fake(2, Moon=(4, 10), Sun=(1, 10))]
    for c in charts:
        for sex in (None, "F"):
            text = B.markdown(c, sex) + json.dumps(B.analyse(c, sex)) + json.dumps(B.findings(c, sex))
            assert not BANNED_SUB.search(text), BANNED_SUB.search(text).group(0)
            assert not BANNED_WORD.search(text), BANNED_WORD.search(text).group(0)


def test_cli_runs(capsys):
    B.main(['1987-02-03', '06:28', '15.35', '75.13', 'Asia/Kolkata'])
    assert "## 21. House chapters" in capsys.readouterr().out
