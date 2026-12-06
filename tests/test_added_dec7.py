"""Tests for the tools built 7 Dec 2026: Sree lagna, Tajika, muhurta, porutham, gochara vedha, samhita, remedies, checklist."""
import datetime as dt
from zoneinfo import ZoneInfo
from engine.chart import build_chart
from engine import dashas_bphs as DB, tajika as TJ, muhurta as MU, matching as MA, transits as TR, samhita as SA, remedies as RM
from engine.complete import ASPECTS, missing

C = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')


def test_sree_lagna_pvr_example_10():
    # PVR Ex 10: Moon 13 Li 06 (193d06m) in Swati (starts 6 Li 40), lagna 25 Vi 05 -> 348d47m
    fake = {"planets": {"Moon": {"lon": 193 + 6 / 60}}, "lagna": {"lon": 175 + 5 / 60, "rashi": 6}}
    sl = DB.sree_lagna(fake)
    assert abs(sl["lon"] - (348 + 47 / 60)) < 0.05


def test_sree_lagna_pvr_exercise():
    # Moon 15 Le 29, lagna 14 Sc 19 -> 12 Cp 22
    fake = {"planets": {"Moon": {"lon": 120 + 15 + 29 / 60}}, "lagna": {"lon": 210 + 14 + 19 / 60, "rashi": 8}}
    sl = DB.sree_lagna(fake)
    assert sl["sign"] == 10 and abs(sl["deg"] - (12 + 22 / 60)) < 0.05


def test_mudda_start_pvr_example_122():
    # (number of the Moon's star lord + completed years) mod 9: 1 + 21 = 22 -> 4 = Rahu
    assert TJ.MUDDA_DAYS[((1 + 21) % 9 or 9) - 1][0] == "Rahu"
    assert sum(d for _, d in TJ.MUDDA_DAYS) == 360


def test_tajika_year_closes():
    r = TJ.year_report(C, 2027)
    m = r["mudda"]; assert abs((m[-1]["to"] - m[0]["from"]).days - 360) <= 1
    assert abs(sum(x["days"] for x in r["patyayini"]) - 365.2425) < 0.05
    assert r["year_lord"] in TJ.SEVEN and len(r["sahams"]) == 36


def test_saham_plus_30_rule():
    # A - B + C; C not between B and A (zodiacally from B) -> add 30
    yc = {"planets": {p: {"lon": 0.0} for p in TJ.SEVEN}, "lagna": 0.0, "lagna_sign": 1, "day": True}
    yc["planets"]["Moon"]["lon"] = 100.0; yc["planets"]["Sun"]["lon"] = 50.0
    yc["lagna"] = 10.0
    s = TJ.sahams(C, yc)["Punya"]          # 100 - 50 + 10 = 60; is 10 between 50 and 100? no -> 90
    assert abs(s["lon"] - 90.0) < 0.01


def test_panchanga_known_day():
    p = MU.panchanga(dt.datetime(2026, 12, 7, 10, 0, tzinfo=ZoneInfo('Asia/Kolkata')), 15.35, 75.13)
    assert p["weekday_name"] == "Monday" and p["tithi"] == 29 and p["star_name"] == "Vishakha"
    assert MU.RAHU_KALAM[1][0] == 2                      # Monday: Rahu kalam is the 2nd eighth of daytime


def test_muhurta_rejects_vishti_and_rikta():
    p = MU.panchanga(dt.datetime(2026, 12, 7, 10, 0, tzinfo=ZoneInfo('Asia/Kolkata')), 15.35, 75.13)
    ok, *_ , bad, _w = MU.judge("business", p)
    assert not ok and any("Vishti" in b for b in bad) and any("rikta" in b for b in bad)


def test_tara():
    assert MU.tara(1, 3)[2] is False and MU.tara(1, 2)[2] is True     # Vipat bad, Sampat good


def test_porutham_tables():
    assert sum(len(v) for v in MA.RAJJU.values()) == 27
    covered = set().union(*MA.VEDHA_PAIRS); assert len(covered) == 27
    b = build_chart('1992-06-10', '09:00', 15.35, 75.13, 'Asia/Kolkata')
    r = MA.porutham(C, b); assert len(r["kootas"]) == 10


def test_gochara_vedha_runs():
    g = TR.gochara(12, dt.date(2026, 12, 7))
    assert set(g) == set(TR.VEDHA) and all("net" in x for x in g.values())


def test_samhita_new_year():
    y = SA.year_view(2027)
    assert y["solar"].month == 4 and 13 <= y["solar"].day <= 15
    assert y["lunar"].month in (3, 4)


def test_remedies_never_a_malefic_gem():
    s = RM.suggest(C)
    for r in s["rows"]:
        if r["planet"] in ("Mars", "Jupiter"): assert "no" in r["gem"]


def test_checklist_has_new_headings():
    assert len(ASPECTS) == 39
    assert "intimacy and physical compatibility" in missing("## Self\n")


def test_hadda_table_rows_close_and_lord():
    assert all(r[-1][0] == 30 and len(r) == 5 for r in TJ.HADDA.values())
    assert TJ.hadda_lord(3.0) == "Jupiter" and TJ.hadda_lord(359.0) == "Saturn"


def test_sphutas_divisions_pvr():
    from engine import sphutas as SP
    assert SP.d8(60.1) == 5 and SP.d8(210.1) == 9          # dual Gemini starts at Leo; fixed Scorpio at Sagittarius
    assert SP.d6(0.1) == 1 and SP.d6(30.1) == 7             # odd from Aries, even from Libra
    assert SP.d5(0.1) == 1 and SP.d5(30.1) == 2
    assert len(SP.D60_NAMES) == 60 and len(SP.D60_WIKI) == 60
    assert SP.d60_part(0.1)["name"] == "Ghora" and SP.d60_part(30.1)["name"] == "Chandrarekha"   # even sign reversed
    y = SP.yogi(C); assert abs((y["avayogi_point"] - y["yogi_point"]) % 360 - 186.667) < 0.02
