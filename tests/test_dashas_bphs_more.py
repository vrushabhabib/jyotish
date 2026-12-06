"""Checks for the dashas added later on 7 Dec 2026 to engine/dashas_bphs.py: totals, sequences, nesting, tiling."""
import datetime as dt
from zoneinfo import ZoneInfo
from engine.chart import build_chart, NAK
from engine import dashas_bphs as DB

C = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')
WHEN = dt.datetime(2026, 12, 7, 12, 0, tzinfo=ZoneInfo('Asia/Kolkata'))
SEC = dt.timedelta(seconds=5)


def _contiguous(periods):
    for a, b in zip(periods, periods[1:]):
        assert abs((b["from"] - a["to"]).total_seconds()) < 1
        assert a["to"] > a["from"]


def _years(periods):
    return sum((p["to"] - p["from"]).total_seconds() for p in periods) / 86400 / DB.YEAR


def test_karaka_seven_karakas_by_degree_and_inclusive_count():
    k = DB.karaka_dasha(C); P = C["planets"]; lag = C["lagna"]["rashi"]
    first7 = k["periods"][:7]
    assert [p["planet"] for p in first7] == sorted(DB.SEVEN, key=lambda x: -P[x]["deg"])
    assert first7[0]["karaka"] == "AK" and first7[-1]["karaka"] == "DK"
    for p in first7:
        assert p["years"] == (P[p["planet"]]["rashi"] - lag) % 12 + 1
    assert k["total"] == sum(p["years"] for p in first7)
    assert _years(k["periods"]) >= 120 - 1e-6
    _contiguous(k["periods"])


def test_yogardha_is_mean_of_chara_and_sthira():
    y = DB.yogardha(C)
    assert len({p["sign"] for p in y["periods"]}) == len(y["periods"])
    for p in y["periods"]:
        assert abs(p["years"] - round((DB.chara_years(C, p["sign"]) + DB.sthira_years(p["sign"])) / 2, 2)) < 1e-9
    _contiguous(y["periods"])


def test_kendradi_bphs_kendras_first_and_chara_years():
    for x in (DB.kendradi_bphs(C), DB.kendradi_bphs(C, from_ak=True)):
        signs = [p["sign"] for p in x["periods"]]
        seed = signs[0]
        assert {(s - seed) % 12 for s in signs[:4]} == {0, 3, 6, 9}
        d = 1 if seed % 2 else -1                 # houses counted backward from an even seed (as in PVR's Kendradi)
        assert {(s - seed) % 12 for s in signs[4:8]} == {(d * k) % 12 for k in (1, 4, 7, 10)}
        for p in x["periods"]:
            assert p["years"] == DB.chara_years(C, p["sign"])
    assert DB.kendradi_bphs(C, from_ak=True)["seed"] == C["planets"][DB._ak(C)]["rashi_name"]


def test_chara_years_range():
    for s in range(1, 13):
        assert 0 <= DB.chara_years(C, s) <= 13


def test_rashi_in_star_starts_at_sree_lagna_sign_and_runs_by_parity():
    r = DB.rashi_in_star(C); signs = [p["sign"] for p in r["periods"]]
    assert signs[0] == DB.sree_lagna(C)["sign"]
    d = 1 if signs[0] % 2 else -1
    assert all((b - a) % 12 == d % 12 for a, b in zip(signs, signs[1:]))


def test_tara_total_order_and_condition():
    t = DB.tara_dasha(C)
    assert t["applies"] and t["seed"] in t["kendra_planets"]
    assert [p["tara"] for p in t["periods"]] == DB.TARA_NAMES
    order = NAK["vimshottari_order"]; i = order.index(t["seed"])
    assert [p["lord"] for p in t["periods"]] == [order[(i + k) % 9] for k in range(9)]
    assert sum(p["years"] for p in t["periods"]) == 120
    _contiguous(t["periods"])


def test_tara_not_applicable_without_kendra_planet():
    fake = {"lagna": {"rashi": 1}, "planets": {p: {"rashi": 2, "deg": 1.0} for p in DB.NINE}, "input": {"local": WHEN}}
    assert DB.tara_dasha(fake)["applies"] is False


def test_naisargika_numbers_and_order():
    n = DB.naisargika(C)
    assert [(p["lord"], p["years"]) for p in n["periods"]] == [("Moon", 1), ("Mars", 2), ("Mercury", 9), ("Venus", 20),
                                                              ("Jupiter", 18), ("Sun", 20), ("Saturn", 50)]
    assert n["total"] == 120
    assert n["periods"][0]["from"] == C["input"]["local"]


def test_ashtakavarga_dasha_order_covers_planets_once():
    a = DB.ashtakavarga_dasha(C)
    who = [o["who"] for o in a["order"]]
    assert who[0] in ("Lagna", "Sun", "Moon")
    assert sorted(w for w in who if w != "Lagna") == sorted(DB.SEVEN)
    groups = [o["group"] for o in a["order"]][1:]
    rank = {"kendra": 0, "panapara": 1, "apoklima": 2}
    assert [rank[g] for g in groups] == sorted(rank[g] for g in groups)


def test_varnada_arithmetic():
    # both odd: add; both even: add, counted back from Pisces; mixed: difference
    assert DB.varnada_number(1, 3) == 4          # Aries 1 + Gemini 3 = 4 -> Cancer
    assert DB.varnada_number(2, 4) == 13 - ((11 + 9) % 12)   # 11 + 9 = 20 -> 8, back from Pisces -> Leo
    assert DB.varnada_number(1, 2) == 10         # |1 - 11| = 10 counted from Aries -> Capricorn
    assert DB.varnada_number(5, 5) == 10         # 5 + 5
    assert DB.varnada_number(7, 11) == 6         # 7 + 11 = 18 -> 6
    for l in range(1, 13):
        for h in range(1, 13):
            assert 1 <= DB.varnada_number(l, h) <= 12


def test_varnada_dasha_seed_is_lagna_or_hora_lagna():
    v = DB.varnada(C)
    assert v["seed"] in (DB.RASHI_NAMES[C["lagna"]["rashi"] - 1], v["hora_lagna"])
    assert len(v["periods"]) <= 12
    _contiguous(v["periods"])


def test_vimshottari_deep_five_levels_nest():
    deep = DB.vimshottari_deep(C, WHEN)
    assert [r["level"] for r in deep] == ["maha", "antar", "pratyantar", "sukshma", "prana"]
    for parent, child in zip(deep, deep[1:]):
        assert parent["from"] - SEC <= child["from"] and child["to"] <= parent["to"] + SEC
    for r in deep:
        assert r["from"] <= WHEN < r["to"]
    # level 3 = parent span x years / 120, and the first sub of each level is the parent's own lord
    y = NAK["vimshottari_years"]
    assert abs(deep[2]["years"] - deep[1]["years"] * y[deep[2]["lord"]] / 120) < 1e-9


def test_vimshottari_deep_first_sub_is_own_lord():
    deep = DB.vimshottari_deep(C, WHEN)
    a = deep[1]
    full_start = a["to"] - dt.timedelta(days=a["years"] * DB.VIM_YEAR)
    d0 = DB.vimshottari_deep(C, full_start + dt.timedelta(minutes=1))
    assert d0[2]["lord"] == a["lord"] and d0[3]["lord"] == a["lord"] and d0[4]["lord"] == a["lord"]


def test_vimshottari_deep_matches_chart_levels():
    from engine.chart import vimshottari, current_dasha
    md, ad = current_dasha(vimshottari(C["planets"]["Moon"]["lon"], C["input"]["local"]), WHEN)
    deep = DB.vimshottari_deep(C, WHEN)
    assert deep[0]["lord"] == md["lord"] and deep[1]["lord"] == ad["lord"]


def test_chara_bphs_sub_orders():
    T = {'Ar': 1, 'Ta': 2, 'Cn': 4, 'Sc': 8, 'Sg': 9, 'Pi': 12}
    for s in range(1, 13):
        o = DB.chara_sub_order_bphs(C, s)
        assert sorted(o) == list(range(1, 13))
        assert o[0] in (s, DB.s_add(s, 6))
    # pattern checks on the generator itself, independent of strength
    o = DB.chara_sub_order_bphs(C, T['Ar']); d = 1 if o[0] % 2 else -1
    assert all((b - a) % 12 == d % 12 for a, b in zip(o, o[1:]))          # movable: one after another
    o = DB.chara_sub_order_bphs(C, T['Sc']); d = 1 if o[0] % 2 else -1
    assert all((b - a) % 12 == (5 * d) % 12 for a, b in zip(o, o[1:]))    # fixed: every sixth
    o = DB.chara_sub_order_bphs(C, T['Sg']); d = 1 if o[0] % 2 else -1
    assert [(x - o[0]) * d % 12 for x in o] == [0, 3, 6, 9, 4, 7, 10, 1, 8, 11, 2, 5]   # dual: kendras from 1st, 5th, 9th


def test_paka_bhoga():
    pb = DB.paka_bhoga([3, 4, 5, 12])
    assert pb[0] == (3, 3) and pb[1] == (4, 5) and pb[2] == (5, 7) and pb[3] == (12, 9)


def test_chara_bphs_subs_tile_each_period():
    x = DB.chara_bphs(C)
    assert len(x["periods"]) == 12
    for p in x["periods"]:
        assert len(p["subs"]) == 12 and sorted(s["sign"] for s in p["subs"]) == list(range(1, 13))
        assert p["subs"][0]["from"] == p["from"] and abs((p["subs"][-1]["to"] - p["to"]).total_seconds()) < 1
        _contiguous(p["subs"])
        assert len(p["subs_knrao"]) == 12


def test_sudarshana_steps_tile_a_year():
    s = DB.sudarshana_months(C, WHEN)
    m = s["months"]
    assert m[0]["from"] == s["year_from"] and m[-1]["to"] == s["year_to"]
    _contiguous(m)
    assert m[0]["house"] == s["year"]["house"]
    assert [x["house"] for x in m] == [(m[0]["house"] - 1 + k) % 12 + 1 for k in range(12)]
    total = dt.timedelta(0)
    for mo in m:
        steps = DB._sud_split(mo["from"], mo["to"], mo["house"], C)
        assert steps[0]["from"] == mo["from"] and steps[-1]["to"] == mo["to"]
        _contiguous(steps)
        total += sum((x["to"] - x["from"] for x in steps), dt.timedelta(0))
        assert all(2.4 < (x["to"] - x["from"]).total_seconds() / 86400 < 2.6 for x in steps)
    assert abs((total - (s["year_to"] - s["year_from"])).total_seconds()) < 1
    st = s["steps"][s["step_index"]]
    assert st["from"] <= WHEN < st["to"]
    assert s["months"][s["month_index"]]["from"] <= WHEN < s["months"][s["month_index"]]["to"]


def test_all_dashas_keeps_old_keys_and_adds_new():
    d = DB.all_dashas(C, WHEN)
    for k in ("applicable", "conditions", "star", "sign", "sree_lagna", "notes"):
        assert k in d
    assert len(d["sign"]) == 7 and all("sign_name" in p for x in d["sign"] for p in x["periods"])
    for k in ("karaka", "yogardha", "kendradi_bphs", "rashi_in_star", "tara", "naisargika", "varnada", "chara_bphs",
              "ashtakavarga_dasha", "vimshottari_deep", "sudarshana", "not_built"):
        assert k in d
    nb = " ".join(d["not_built"])
    for word in ("Manduka", "Panchasvara", "Shula", "Sandhya", "Paindi"):
        assert word in nb


def test_markdown_real_chart():
    md = DB.markdown(C, WHEN)
    assert "## 17." in md
    for word in ("Karaka", "Yogardha", "Kendradi BPHS", "Rashi (in the star)", "Naisargika", "Varnada", "Tara",
                 "Ashtakavarga dasha order", "prana", "Sudarshana", "Not built"):
        assert word in md, word
    md2 = DB.markdown(build_chart('1990-07-15', '22:10', 28.61, 77.21, 'Asia/Kolkata'))
    assert "| maha |" in md2
