"""Tests for engine/dasha_reading.py - rules for reading the periods (built 7 Dec 2026)."""
import datetime as dt
import re
from zoneinfo import ZoneInfo

from engine.chart import build_chart
from engine import dasha_reading as DR

C = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')
WHEN = dt.datetime(2026, 12, 7, 12, 0, tzinfo=ZoneInfo('Asia/Kolkata'))
ALL = {p: 1 for p in DR.PLANETS}          # every planet in Aries unless moved


def _signs(**kw):
    s = dict(ALL); s.update(kw); return s


def _verses(rules, tone=None):
    return {r["verse"] for r in rules if tone is None or r["tone"] == tone}


# ---------------------------------------------------------------------------------- 1. sign-dasha rules (BPHS 50)
def test_malefic_in_trine_or_8th_gives_sorrow():
    s = _signs(Saturn=5)                                   # Leo = 5th from Aries
    assert "BPHS 50.4" in _verses(DR.sign_dasha_rules(1, s), "hard")
    s = _signs(Jupiter=5)
    assert "BPHS 50.4" not in _verses(DR.sign_dasha_rules(1, s))


def test_3rd_6th_malefic_victory_benefic_defeat():
    r = DR.sign_dasha_rules(1, _signs(Mars=3))
    assert any(x["verse"] == "BPHS 50.5" and x["tone"] == "good" for x in r)
    r = DR.sign_dasha_rules(1, _signs(Venus=6))
    assert any(x["verse"] == "BPHS 50.5" and x["tone"] == "hard" for x in r)


def test_11th_any_planet_gain():
    assert "BPHS 50.6" in _verses(DR.sign_dasha_rules(1, _signs(Saturn=11)), "good")


def test_occupant_and_owner_nature():
    # Taurus (Venus's sign) holding only benefics
    s = {p: 7 for p in DR.PLANETS}; s.update(Jupiter=2, Venus=2)
    assert "BPHS 50.6-7" in _verses(DR.sign_dasha_rules(2, s), "good")
    # Capricorn (Saturn's sign) holding only a malefic: sorrow throughout
    s = {p: 4 for p in DR.PLANETS}; s.update(Mars=10)
    assert "BPHS 50.9" in _verses(DR.sign_dasha_rules(10, s), "hard")


def test_obstruction_place():
    assert DR.obstruction_place(1) == 11 and DR.obstruction_place(4) == 2 and DR.obstruction_place(7) == 5 \
        and DR.obstruction_place(10) == 8                  # the four the verse names (BPHS 50.20)
    assert DR.obstruction_place(2) == 10 and DR.obstruction_place(3) == 9     # convention ours
    s = {p: 6 for p in DR.PLANETS}; s.update(Saturn=11)     # Saturn own sign in Aquarius = obstruction of Aries
    r = DR.sign_dasha_rules(1, s)
    assert "BPHS 50.22" in _verses(r, "good") and "BPHS 50.21" in _verses(r, "hard")
    s = {p: 6 for p in DR.PLANETS}
    assert any(x["verse"] == "BPHS 50.22" and "empty" in x["text"] for x in DR.sign_dasha_rules(1, s))


def test_start_and_end_signs():
    s = {p: 6 for p in DR.PLANETS}; s.update(Rahu=3)
    r = DR.sign_dasha_rules(1, s, start_sign=3, end_sign=2)
    assert "BPHS 50.47" in _verses(r, "hard")
    r = DR.sign_dasha_rules(1, s, start_sign=2, end_sign=3)
    assert "BPHS 50.46" in _verses(r, "hard")
    # start and end both in benefics' signs (Taurus, Cancer)
    assert "BPHS 50.36" in _verses(DR.sign_dasha_rules(1, s, start_sign=2, end_sign=4), "good")


def test_rahu_ketu_four_signs():
    s = {p: 6 for p in DR.PLANETS}
    assert "BPHS 50.42" in _verses(DR.sign_dasha_rules(12, s), "good")
    assert "BPHS 50.42" not in _verses(DR.sign_dasha_rules(5, s))


def test_sub_period_sign_rules():
    s = {p: 6 for p in DR.PLANETS}; s.update(Saturn=1, Sun=5)     # Sun exalted in Aries? no - Sun in Leo; Saturn debilitated in Aries
    r = DR.sub_sign_rules(1, s)
    assert "BPHS 50.24" in _verses(r, "hard") and "BPHS 50.25" in _verses(r, "hard")
    s = {p: 6 for p in DR.PLANETS}; s.update(Jupiter=4)
    assert "BPHS 50.26" in _verses(DR.sub_sign_rules(8, s), "good")   # Cancer is a trine of Scorpio


def test_chara_and_narayana_readings_real_chart():
    for fn in (DR.chara_reading, DR.narayana_reading):
        r = fn(C, WHEN)
        assert r["periods"] and sum(p["current"] for p in r["periods"]) == 1
        cur = next(p for p in r["periods"] if p["current"])
        assert cur["start"] <= WHEN < cur["end"] and "sub" in cur
        assert all(x["verse"].startswith("BPHS 50.") for p in r["periods"] for x in p["rules"])


# ---------------------------------------------------------------------------------- 2. grades
def test_grades():
    g = lambda p, lon, **k: DR.grade(p, lon, **k)["grade"]
    assert g("Sun", 10.0) == "complete"                    # deep exaltation, 10 Aries
    assert g("Sun", 10.0, combust=True) == "full"
    assert g("Sun", 25.0) == "full"
    assert g("Sun", 190.0) == "empty"                      # deep debilitation, 10 Libra
    assert g("Sun", 205.0) == "lowest"
    assert g("Jupiter", 0 + 15.0, d9_sign=1) == "middling"     # Aries = Mars's sign, a friend of Jupiter
    # Jupiter in Capricorn 15 (debilitated) is lowest; in Aquarius it moves up toward Cancer -> ascending
    assert g("Jupiter", 315.0, d9_sign=11) == "ascending"
    assert g("Jupiter", 150.0, d9_sign=7) == "lowest"           # Virgo (enemy) with a Libra (enemy) navamsa
    assert g("Saturn", 255.0, d9_sign=9) == "descending"        # Sagittarius (neutral): past Libra, heading to Aries
    assert DR.grade("Jupiter", 170.0, d9_sign=6)["direction"] == "descending"   # Virgo: past Cancer, heading to Capricorn
    assert DR.grade("Rahu", 50.0)["grade"] == "not graded"


def test_mixed_flag():
    assert DR.grade("Sun", 130.0, d9_sign=7)["mixed"] is True     # own sign, debilitation navamsa


# ---------------------------------------------------------------------------------- 3. start chart
def test_judge_start_good_and_hard():
    # lagna Aries; Jupiter in the 10th (Capricorn); Moon in Pisces = 3rd from Capricorn -> good
    pos = {p: 100.0 for p in DR.PLANETS}; pos.update(Jupiter=275.0, Moon=345.0)
    r = DR.judge_start("Jupiter", pos, 1)
    assert r["lord_house"] == 10 and r["lord_ok"] and r["moon_ok"] and r["verdict"] == "good"
    assert r["house_that_grows"] == 12
    # Jupiter in the 8th (Scorpio), Moon in Gemini (8th from Scorpio, Mercury's sign = enemy) -> hard
    pos.update(Jupiter=215.0, Moon=65.0)
    r = DR.judge_start("Jupiter", pos, 1)
    assert r["verdict"] == "hard" and r["moon_sign_result"] == "learning, friends, money"


def test_start_chart_uses_ephemeris():
    m = C["dasha"]["maha"][2]
    r = DR.start_chart(C, m["lord"], m["start"])
    assert 1 <= r["lord_house"] <= 12 and r["verdict"] in ("good", "mixed", "hard") and r["lagna_at_moment"]


# ---------------------------------------------------------------------------------- 4. star counts
def test_star_counts():
    # birth star lord Mercury: order Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury
    assert DR.star_number("Mercury", "Mercury") == 1
    assert DR.star_number("Ketu", "Mercury") == 2
    assert DR.star_number("Venus", "Mercury") == 3
    assert DR.star_number("Saturn", "Mercury") == 9
    assert DR.star_judgement("Venus", "Mercury", 4)["tone"] == "hard"          # 3rd star (PD 20.23)
    assert DR.star_judgement("Jupiter", "Mercury", 4)["tone"] == "good"         # 8th star (JP 18.25)
    # lord of the 8th from the birth sign: Moon in Cancer -> Aquarius -> Saturn
    assert any("8th from the birth sign" in n for n in DR.star_judgement("Saturn", "Ketu", 4)["notes"])
    assert DR.order_in_life("Saturn", 4) and DR.order_in_life("Jupiter", 6) and DR.order_in_life("Rahu", 5)
    assert not DR.order_in_life("Saturn", 5)


# ---------------------------------------------------------------------------------- 5. ten states
def test_ten_states():
    assert DR.ten_states("Sun", 10.0, 1)["main"] == "blazing"
    assert DR.ten_states("Sun", 190.0, 1)["main"] == "afraid"
    assert DR.ten_states("Mars", 15.0 + 0, 1, combust=True)["main"] == "crippled"
    assert DR.ten_states("Moon", 105.0, 4)["main"] == "at ease"
    assert DR.ten_states("Venus", 280.0, 3)["main"] == "glad"                 # Capricorn: Saturn a friend of Venus
    assert DR.ten_states("Jupiter", 45.0, 3)["main"] == "poor"                # Taurus: Venus an enemy
    assert DR.ten_states("Mars", 15.0, 1, war_loser=True)["main"] == "oppressed"
    assert set(DR.chart_states(C)) == set(DR.SEVEN)


# ---------------------------------------------------------------------------------- 6. parts of a period
def test_period_parts():
    st, en = dt.datetime(2020, 1, 1), dt.datetime(2026, 1, 1)
    m = DR.period_parts("Saturn", 7, 10, ["Jupiter"], st, en)
    assert m["parts"][0].startswith("its dignity") and m["parts"][1].startswith("its house") and "Jupiter" in m["parts"][2]
    b = DR.period_parts("Jupiter", 4, 4, [])
    assert b["parts"][0].startswith("its house") and b["parts"][1].startswith("its sign") and b["rising"] == "back-rising"
    assert DR.rising_type(5) == "head-rising" and DR.rising_type(12) == "both-ways"
    assert m["thirds"][0][0] == st and m["thirds"][2][1] == en


# ---------------------------------------------------------------------------------- 7. Moon in transit
def test_moon_vs_lord():
    assert DR.moon_vs_lord("Saturn", 9, 7)["good"]          # 3rd from Saturn
    assert not DR.moon_vs_lord("Saturn", 8, 7)["good"]      # 2nd from Saturn, Mars's sign (enemy), not exaltation
    assert DR.moon_vs_lord("Saturn", 7, 2)["good"]          # Libra is Saturn's exaltation
    assert DR.lord_transit("Jupiter", 4) == "comfort" and DR.lord_transit("Jupiter", 10) == "hardship"


# ---------------------------------------------------------------------------------- interface and real chart
def test_analyse_real_chart():
    a = DR.analyse(C, WHEN)
    assert a["current_index"] is not None and a["maha"][a["current_index"]]["current"]
    assert a["transit"] and a["transit"]["lord"] == a["maha"][a["current_index"]]["lord"]
    cur = a["maha"][a["current_index"]]
    assert sum(x["current"] for x in cur["antar"]) == 1
    assert a["status"] == "tradition, untested"


def test_findings_shape():
    f = DR.findings(C, WHEN)
    assert f and len({x["id"] for x in f}) == len(f)
    for x in f:
        assert x["id"].startswith("DR.") and x["part"] in (4, 5, 12) and x["weight"] == "note"
        assert x["rule"] == "dasha_reading" and "untested" in x["text"]
    assert any(x["part"] == 5 for x in f) and any(x["part"] == 12 for x in f)
    assert re.search(r"BPHS|BJ|JP|PD", " ".join(x["text"] for x in f))


def test_markdown_header():
    md = DR.markdown(C, WHEN)
    assert md.startswith("\n## 23. How to read the periods - grades, start charts, star counts, sign-dasha rules (built 7 Dec 2026)\n")
    assert "convention ours" in md and "BPHS 50.4" in md


def test_cli(capsys):
    assert DR.main(['1987-02-03', '06:28', '15.35', '75.13', 'Asia/Kolkata']) == 0
    assert "## 23." in capsys.readouterr().out


BANNED = ["death", "die", "dying", "widow", "illness", "disease", "sons", "daughters", "maraka"]


def test_guardrail_words():
    texts = [DR.markdown(C, WHEN)] + [x["text"] for x in DR.findings(C, WHEN)]
    other = build_chart('1990-07-15', '22:10', 28.61, 77.21, 'Asia/Kolkata')
    texts += [DR.markdown(other, WHEN)] + [x["text"] for x in DR.findings(other, WHEN)]
    blob = "\n".join(texts).lower()
    for w in BANNED:
        assert not re.search(r"\b" + w + r"\b", blob), w
        assert w not in blob or w == "die" and not re.search(r"\bdie", blob), w
