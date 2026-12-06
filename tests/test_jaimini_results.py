"""Tests for engine.jaimini_results (built 7 Dec 2026): Karakamsa (BPHS 33), arudha (29), Upapada (30), graha arudha
(29.6), connection with rulers (40), raja yogas of 39 not coded elsewhere, Moon yoga (37.2-4), renunciation details
(79.9-13, Brihat Jataka 15.1-2) and the guardrail on words."""
import copy, datetime as dt, re, subprocess, sys
from engine.chart import build_chart, varga_rashi, dignity
from engine import ephemeris as E
from engine import jaimini_results as JR

C = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')
PARTS = {2, 3, 6, 7, 10, 12, 13}
BAD = re.compile(r"\b(death|die[sd]?|dying|widow\w*|illness\w*|disease\w*|sons|daughters?)\b", re.I)

# degrees fix the karakas: Sun AK, Moon AmK, Mars BK, Mercury MK, Jupiter PK, Venus GK, Saturn DK
DEG = {"Sun": 29.0, "Moon": 25.0, "Mars": 20.0, "Mercury": 15.0, "Jupiter": 10.0, "Venus": 5.0, "Saturn": 2.0,
       "Rahu": 12.0, "Ketu": 12.0}


def fake(lagna, signs, deg=None, d9=None, lagna_d9=None):
    """A chart dict with planets in the given signs (all nine must be given)."""
    c = copy.deepcopy(C); deg = {**DEG, **(deg or {})}
    c["lagna"]["rashi"] = lagna; c["lagna"]["lon"] = (lagna - 1) * 30 + 1.0
    c["lagna"]["vargas"] = {"D9": lagna_d9 or varga_rashi(c["lagna"]["lon"], 9), "D3": lagna}
    for p, s in signs.items():
        lon = (s - 1) * 30 + deg[p]
        c["planets"][p].update(rashi=s, lon=lon, deg=deg[p], D9=varga_rashi(lon, 9), D3=varga_rashi(lon, 3),
                               dignity=dignity(p, lon), combust=False, bhava=(s - lagna) % 12 + 1)
    for p, s in (d9 or {}).items():
        c["planets"][p]["D9"] = s
    return c


BASE = {"Sun": 1, "Moon": 4, "Mars": 6, "Mercury": 12, "Jupiter": 9, "Venus": 11, "Saturn": 10, "Rahu": 3, "Ketu": 9}


def ids(c, **kw):
    return {h["id"]: h for h in JR.analyse(c, **kw)["results"]}


def test_karakamsa_is_navamsa_of_atmakaraka():
    a = JR.analyse(C)
    assert a["atmakaraka"] == "Saturn" and a["karakamsa"]["sign"] == "Kumbha"      # engine.analysis gives the same


def test_saturn_7th_from_karakamsa_older_spouse():
    c = fake(1, {**BASE, "Saturn": 7}, d9={"Sun": 1})                               # Karakamsa Aries, Saturn in Libra
    h = ids(c)["JR.ks.7"]
    assert "older" in h["text"] and h["part"] == 10 and "33.47-48" in h["source"]


def test_planet_in_karakamsa_work_and_house_4th():
    c = fake(1, {**BASE, "Jupiter": 1, "Sun": 1, "Mars": 4}, d9={"Sun": 1})
    r = ids(c)
    assert "scripture" in r["JR.ks.jupiter"]["text"] and r["JR.ks.jupiter"]["part"] == 6
    assert "ruler's service" in r["JR.ks.sun"]["text"]
    assert "JR.ks.4" not in r                                                    # Mars alone in the 4th names no house
    c = fake(1, {**BASE, "Jupiter": 4}, d9={"Sun": 1})
    assert "wood" in ids(c)["JR.ks.4"]["text"]


def test_learning_moon_with_jupiter_in_5th():
    c = fake(1, {**BASE, "Moon": 5, "Jupiter": 5}, d9={"Sun": 1})
    h = ids(c)["JR.ks.learn5"]
    assert "author, skilled in all learning" in h["text"] and "Sankhya" not in h["text"]


def test_rahu_karakamsa_drops_thief():
    c = fake(1, {**BASE, "Rahu": 1}, d9={"Sun": 1})
    t = ids(c)["JR.ks.rahu"]["text"]
    assert "machines" in t and "thief" not in t


def test_arudha_a7_kendra_from_al():
    # Aries lagna, Mars in Gemini -> AL Leo; Venus in Sagittarius -> A7 Aquarius, 7th from AL
    c = fake(1, {**BASE, "Mars": 3, "Venus": 9})
    a = JR.analyse(c)
    assert a["AL"] == "Simha" and a["A7"] == "Kumbha"
    r = {h["id"]: h for h in a["results"]}
    assert "friendship" in r["JR.al.a7friend"]["text"] and "JR.al.a7wealth" in r
    assert "JR.al.11" in r                                                       # Mars sits in the 11th from AL


def test_arudha_12th_expense_sources():
    c = fake(1, {**BASE, "Mars": 3, "Jupiter": 4})                              # 12th from AL Leo = Cancer, Jupiter there
    r = ids(c)
    assert "taxes" in r["JR.al.12src"]["text"]


def test_upapada_gemini_and_family():
    # Aries lagna: 12th Pisces, lord Jupiter in Aries -> UL Taurus, its 2nd Gemini (30.10)
    c = fake(1, {**BASE, "Jupiter": 1})
    a = JR.analyse(c); r = {h["id"]: h for h in a["results"]}
    assert a["UL"] == "Vrishabha" and "JR.ul.gemini" in r
    # Jupiter in Cancer -> UL Scorpio (5th from Cancer), lord Mars, exalted in Capricorn (30.14)
    c = fake(1, {**BASE, "Jupiter": 4, "Mars": 10})
    a = JR.analyse(c); r = {h["id"]: h for h in a["results"]}
    assert a["UL"] == "Vrishchika" and "good family" in r["JR.ul.family"]["text"]


def test_upapada_harder_reading_cancelled_by_benefic():
    c = fake(1, {**BASE, "Jupiter": 1, "Saturn": 2, "Venus": 2})               # UL Taurus, Saturn and Venus there
    r = ids(c)
    assert "JR.ul.hard_cancel" in r and "JR.ul.hard" not in r


def test_graha_arudha():
    c = fake(1, {**BASE, "Sun": 1, "Moon": 4})
    g = JR.analyse(c)["graha_arudha"]
    assert g["Sun"]["sign"] == "Dhanu"                                         # Aries -> Leo (5), Leo + 5 = Sagittarius
    assert g["Moon"]["sign"] == "Mesha"                                         # own sign -> 10th from Cancer


def test_bphs40_amatya_and_royal_marks():
    c = fake(1, {**BASE, "Sun": 1, "Moon": 4, "Venus": 4})                     # AK Sun Aries; AmK Moon 4th; Venus 4th
    r = ids(c)
    assert "JR.40.6" in r and "JR.40.14" in r and r["JR.40.14"]["part"] == 6


def test_39_3_ak_with_pk_graded():
    c = fake(1, {**BASE, "Sun": 1, "Jupiter": 1})                              # AK Sun (exalted) with PK Jupiter
    h = ids(c)["JR.39.3.sun_jupiter"]
    assert "half" in h["text"] and h["convention"]


def test_39_29_four_lords_aspect_lagna():
    c = fake(1, {**BASE, "Moon": 7, "Venus": 7, "Saturn": 7, "Mars": 6})
    assert "JR.39.29" in ids(c)


def test_39_43_vargottama_lagna_aspected_by_four():
    c = fake(1, {**BASE, "Sun": 7, "Mars": 7, "Mercury": 7, "Saturn": 7, "Venus": 7}, lagna_d9=1)
    assert "JR.39.43" in ids(c)
    c = fake(1, {**BASE, "Sun": 7, "Mars": 7, "Mercury": 7, "Saturn": 7, "Venus": 7}, lagna_d9=2)
    assert "JR.39.43" not in ids(c)


def test_39_40_birth_after_midday():
    i = C["input"]; r, s = E.sun_times(i["jd_ut"], i["lat"], i["lon"])
    noon_local = i["local"] + dt.timedelta(days=(r + s) / 2 - i["jd_ut"])
    t = noon_local + dt.timedelta(minutes=20)
    c = build_chart('1987-02-03', t.strftime('%H:%M'), 15.35, 75.13, 'Asia/Kolkata')
    assert "JR.39.40" in ids(c)
    c = build_chart('1987-02-03', (noon_local + dt.timedelta(hours=3)).strftime('%H:%M'), 15.35, 75.13, 'Asia/Kolkata')
    assert "JR.39.40" not in ids(c)


def test_moon_yoga_37_day_jupiter():
    c = fake(1, {**BASE, "Moon": 4, "Jupiter": 10}, d9={"Moon": 4})
    assert "JR.37.2" in ids(c, kind="day")
    r = ids(c, kind="night")                                                     # Venus does not aspect: no good form
    assert "wealth and happiness" not in (r.get("JR.37.2") or {}).get("text", "")
    assert "not judged" in ids(c, kind="twilight")["JR.37.2"]["text"]


def test_renunciation_war_defeat():
    # four planets in Capricorn (79.2-3); Mars (exalted, strongest) in war with Venus and ahead of it -> defeated
    c = fake(1, {**BASE, "Mars": 10, "Mercury": 10, "Jupiter": 10, "Venus": 10, "Saturn": 2},
             deg={"Mars": 10.5, "Venus": 10.0, "Mercury": 20.0, "Jupiter": 25.0})
    r = ids(c)
    assert "JR.rn.base" in r and "Mars" in r["JR.rn.base"]["text"]
    assert "given up" in r["JR.rn.war.mars"]["text"] and "15.1" in r["JR.rn.war.mars"]["source"]


def test_no_renunciation_details_without_base_yoga():
    assert not [h for h in JR.analyse(C)["results"] if h["family"] == "renunciation"]


def test_real_chart_interface():
    a = JR.analyse(C)
    assert a["results"] and a["excluded"] and a["conventions"]
    for h in a["results"]:
        assert h["source"].startswith("BPHS") and h["part"] in PARTS
    f = JR.findings(C)
    assert f and all(x["id"].startswith("JR.") and x["part"] in PARTS and x["weight"] == "note"
                     and x["rule"] == "jaimini_results" for x in f)
    md = JR.markdown(C)
    assert md.startswith("\n## 22. Karakamsa, arudha and upapada results; raja yogas of BPHS 39-40 (built 7 Dec 2026)\n")
    ex = " ".join(e["verse"] for e in a["excluded"])
    assert "30.17-22" in ex and "33.49" in ex and "30.8" in ex


def test_guardrail_words():
    charts = [C, build_chart('1990-07-15', '22:10', 28.61, 77.21, 'Asia/Kolkata'),
              build_chart('1975-11-30', '13:05', 19.07, 72.88, 'Asia/Kolkata'),
              fake(1, {**BASE, "Saturn": 7, "Rahu": 7}, d9={"Sun": 1}),
              fake(1, {**BASE, "Mars": 10, "Mercury": 10, "Jupiter": 10, "Venus": 10, "Saturn": 2},
                   deg={"Mars": 10.5, "Venus": 10.0, "Mercury": 20.0, "Jupiter": 25.0})]
    for c in charts:
        text = JR.markdown(c) + " ".join(x["text"] for x in JR.findings(c))
        assert not BAD.search(text), BAD.search(text).group(0)


def test_cli():
    out = subprocess.run([sys.executable, "-m", "engine.jaimini_results", "1987-02-03", "06:28", "15.35", "75.13", "Asia/Kolkata"],
                         capture_output=True, text=True, check=True).stdout
    assert "## 22." in out and "Karakamsa" in out
