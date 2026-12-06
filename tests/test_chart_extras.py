"""Tests for engine/chart_extras.py (built 7 Dec 2026): one block per family, a real-chart run, and the guardrail."""
import datetime as dt
import re
from engine.chart import build_chart, RASHI_NAMES
from engine import chart_extras as X

C = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')
F = build_chart('1955-06-10', '10:00', 15.35, 75.13, 'Asia/Kolkata')
DAY = dt.date(2026, 12, 7)


# ---------------------------------------------------------------- 1. transit refinements
def test_good_places_pd_26_2():
    assert X.GOOD["Jupiter"] == {2, 5, 7, 9, 11}
    assert X.GOOD["Venus"] == {1, 2, 3, 4, 5, 8, 9, 11, 12}          # everywhere except 10, 7, 6
    assert X.GOOD["Rahu"] == X.GOOD["Sun"]                           # nodes "like the Sun"
    assert all(11 in v for v in X.GOOD.values())                     # every planet in the 11th


def test_third_of_sign_three_texts():
    assert X.THIRD["Sun"] == X.THIRD["Mars"] == "first"
    assert X.THIRD["Jupiter"] == X.THIRD["Venus"] == "middle"
    assert X.THIRD["Moon"] == X.THIRD["Saturn"] == "last"
    assert X.THIRD["Mercury"] == "throughout" and "Ketu" not in X.THIRD


def test_transit_now_structure_and_modifiers():
    t = X.transit_now(C, DAY)
    assert set(t["planets"]) == set(X.NINE)
    for p, r in t["planets"].items():
        assert r["house_from_moon"] == (r["sign"] - C["moon_rashi"]) % 12 + 1
        assert r["favourable"] == (r["house_from_moon"] in X.GOOD[p])
        if r["in_its_third"] is not None and X.THIRD[p] != "throughout":
            assert r["in_its_third"] == (X.THIRD[p] == r["third_now"])
        if p in X.SEVEN and r["dignity"].startswith(("Exalted", "Own", "Moolatrikona")):
            assert r["net"] in ("full", "no harm", "good but obstructed")      # PD 26.31
    assert len(t["sensitive_stars"]) == 3


def test_sensitive_stars_are_1_10_19():
    t = X.transit_now(C, DAY)
    names = list(t["sensitive_stars"])
    n = X.NAK_NAMES.index(C["janma_nakshatra"])
    assert names == [X.NAK_NAMES[n], X.NAK_NAMES[(n + 9) % 27], X.NAK_NAMES[(n + 18) % 27]]


def test_eclipse_detection_known_dates():
    s = X._syzygies(dt.date(2026, 3, 3))
    assert any(e["kind"] == "full" and e["eclipse"] and e["date"] in ("2026-03-03", "2026-03-02") for e in s)
    s = X._syzygies(dt.date(2026, 8, 12))
    assert any(e["kind"] == "new" and e["eclipse"] for e in s)
    s = X._syzygies(dt.date(2026, 6, 1))
    assert not any(e["eclipse"] for e in s)


# ---------------------------------------------------------------- 2. ashtakavarga extras
def test_avoid_days_moon_table():
    a = X.avoid_days(C, DAY)
    row = list(a["moon_table"].values()); assert sum(row) == 49
    assert all(a["moon_table"][s] <= 3 for s in a["avoid_signs"])
    for sp in a["spans"]:
        assert sp["sign_name"] in a["avoid_signs"]


def test_karaka_houses():
    k = X.karaka_houses(C, DAY)
    assert {p: k[p]["house"] for p in k} == {"Mars": 3, "Mercury": 4, "Jupiter": 5}
    mars = C["planets"]["Mars"]["rashi"]
    assert k["Mars"]["sign"] == RASHI_NAMES[(mars - 1 + 2) % 12]


def test_kakshya_per_planet():
    k = X.kakshya_now(C, DAY)
    assert set(k) == set(X.SEVEN)
    for p, r in k.items():
        assert 1 <= r["part"] <= 8 and r["kakshya_lord"] == X_KAK[r["part"] - 1]


X_KAK = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Lagna"]


# ---------------------------------------------------------------- 3. elements
def test_temperament():
    t = X.temperament(C, DAY)
    assert t["strongest"] in X.ELEMENT and X.ELEMENT[t["strongest"]] in t["elements"]
    assert t["dasha_lustre"]["dasha_lord"] == "Venus" and t["dasha_lustre"]["element"] == "water"
    assert X.ELEMENT["Moon"] == "water" and X.ELEMENT["Sun"] == "fire"


# ---------------------------------------------------------------- 4. qualities
def test_gunas_and_match():
    g = X.gunas(C)
    assert g["by_strongest"] == X.GUNA[g["strongest"]] and "ambiguity" in g
    m = X.gunas_match(C, C)
    assert m["steady"] is True
    fake = {"lagna": {"rashi": 1}, "planets": {p: {"rashi": 1 if p == "Mars" else 7} for p in X.SEVEN}, "input": {}}
    assert X.gunas(fake)["by_rising"] == "tamas"
    assert X._majority(["Sun", "Mars"]) == "mixed"


# ---------------------------------------------------------------- 5. graded dignities
def test_graded_dignities():
    g = X.graded_dignities(C)["planets"]
    for p, x in g.items():
        assert x["count"] == len(x["good_divisions"]) <= 10
        assert x["grade"] == X.GRADE.get(x["count"])
    assert g["Jupiter"]["count"] >= 1 and "D1" in g["Jupiter"]["good_divisions"]      # Jupiter in Pisces
    assert X.GRADE[2] == "Parijata" and X.GRADE[9] == "Airavata"


# ---------------------------------------------------------------- 6. vimshopaka
def test_vimshopaka_second_measure():
    v = X.vimshopaka_combined(C)["planets"]
    assert v["Sun"]["second"] is None
    for p, x in v.items():
        if p != "Sun":
            assert abs(x["second"] - 20 * x["elongation"] / 180) < 0.11
    assert X._band(4) == "none" and X._band(16) == "full"


# ---------------------------------------------------------------- 7. father
def test_with_father():
    r = X.with_father(C, F)
    assert set(r["readings"]) == {"father_moon_sign", "father_lagna"}
    fake_child = dict(C); fake_child["lagna"] = dict(C["lagna"]); fake_child["lagna"]["rashi"] = (F["moon_rashi"] + 1) % 12 + 1
    r2 = X.with_father(fake_child, F)
    assert r2["readings"]["father_moon_sign"]["lives_on_fathers_wealth"]


# ---------------------------------------------------------------- 8. lookups
def test_lookups():
    lk = X.lookups(C)
    assert set(lk["planets"]) == set(X.PLANET_ORDER)
    sun = [y for y in lk["planets"]["Sun"]["lookups"] if y["source"].startswith("PD 8")][0]
    assert sun["text"] and "PD 8.1-4" in sun["pointer"]
    assert lk["birth_star"]["star"] == "Revati" and lk["birth_star"]["text"]
    assert any(c["planets"] == ["Moon", "Jupiter"] and "valiant" in c["text"] for c in lk["conjunctions"])


def test_scrub():
    assert "(some words left out: guardrail)" in X._scrub("wealthy, long-lived, brave")
    assert "[" not in X._scrub("good, [hidden], fine")


# ---------------------------------------------------------------- 9. exposed values and argala
def test_exposed():
    e = X.exposed(C)
    assert len(e["bhava_bala"]) == 12 and len(e["houses_from_sun"]) == 12
    assert e["houses_from_sun"][1]["sign"] == RASHI_NAMES[C["planets"]["Sun"]["rashi"] - 1]
    assert e["d40_d45"]["Sun"]["D40"] == RASHI_NAMES[C["planets"]["Sun"]["D40"] - 1]


def test_argala_refined():
    a = X.argala_refined(C)
    assert len(a["houses"]) == 12 and set(a["planets"]) == set(X.NINE)
    for k in ("lagna", "7th", "AL (arudha lagna)"):
        assert k in a["points"]
    # 31.4: equal numbers but a weaker obstructor does not block
    strength = {p: 1.0 for p in X.NINE}
    lag = C["lagna"]["rashi"]
    r = X.argala_on(C, lag, strength)
    assert all(len(b["obstructed_by"]) >= len(b["planets"]) for b in r["blocked"])


# ---------------------------------------------------------------- interface, real chart, guardrail
def test_interface_real_chart():
    a = X.analyse(C, DAY)
    for k in ("transit", "avoid_days", "karaka_houses", "kakshya", "temperament", "gunas", "graded_dignities",
              "vimshopaka", "lookups", "exposed", "argala", "excluded"):
        assert k in a
    md = X.markdown(C, DAY)
    assert md.startswith("\n## 24. Strength grades, temperament, transit refinements and lookups (built 7 Dec 2026)\n")
    fs = X.findings(C)
    assert fs and all(f["id"].startswith("CE.") and f["weight"] == "note" and f["rule"] == "chart_extras"
                      and f["part"] in (2, 3, 5, 8, 10) and re.search(r"\d+\.\d+|BJ 16", f["text"]) for f in fs)


BANNED = re.compile(r"\b(death|die|widow|illness|disease|sons|daughters)\b", re.I)


def test_guardrail_words():
    for ch in (C, F):
        md = X.markdown(ch, DAY)
        assert not BANNED.search(md), BANNED.search(md)
        for f in X.findings(ch):
            assert not BANNED.search(f["text"])
    assert any(v.startswith("BPHS 70.31") for v, _ in X.EXCLUDED)
