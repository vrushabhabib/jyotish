"""Rule 21/22 (15 Nov 2026): third-level table and the birth-time scan. Invented birth, no real person."""
import datetime as dt
from engine import rectify as R
from engine.control import RULES, score

B = ("1990-01-01", "10:00", 12.97, 77.59, "Asia/Kolkata")


def test_fine_rows_are_continuous_and_cover_the_range():
    rows = R.fine(*B, "F", dt.date(2020, 1, 1), dt.date(2023, 1, 1))
    assert rows and rows[0]["from"] <= dt.date(2020, 1, 1) and rows[-1]["to"] >= dt.date(2023, 1, 1)
    for a, b in zip(rows, rows[1:]):
        assert abs((b["from"] - a["to"]).days) <= 1
    assert all(set(r["areas_pd"]) <= set(R.AREAS) for r in rows)


def test_scan_finds_a_change_of_rising_sign_and_never_chooses():
    segs = R.scan(B[0], "08:00", "13:00", *B[2:], "F", step=10, stated="10:00")
    assert len({s["lagna"] for s in segs}) >= 2
    assert any(abs(x) > 20 for s in segs for x in s["shift"])          # hours of doubt move the dasha dates by weeks
    md = R.scan_markdown(segs, 0)
    assert "does not choose a time" in md and "Only 0 dated events" in md


def test_third_level_rules_are_scored_only_on_day_dated_events():
    assert "pd_link" in RULES and "adpd_link" in RULES
    ev = [{"area": "career", "date": "2015-06-01", "exact": False}, {"area": "career", "date": "2016-03-10", "exact": True}]
    hits, base = score({"date": B[0], "time": B[1], "lat": B[2], "lon": B[3], "tz": B[4]}, "F", ev)
    assert base["ad_link"] == 2 and base["pd_link"] == 1 and base["adpd_link"] == 1
    assert hits["adpd_link"] <= hits["pd_link"] <= 1


def test_hybrid_sheet_gives_subject_verdict_and_hold_line_for_every_period():
    from engine import hybrid as H
    rs = H.rows(*B, "F", dt.date(2018, 1, 1), dt.date(2026, 1, 1), dt.date(2024, 1, 1), dt.date(2025, 1, 1))
    assert rs and all(r["verdict"] in ("favourable", "mixed", "difficult") for r in rs)
    assert any(r["fine"] for r in rs) and all(set(r["holds"]) | set(r["not_hold"]) == set(H.AREAS) for r in rs)
    md = H.markdown(rs)
    assert "Tradition's verdict" in md and "Hold line" in md and "age" in md
    assert "hold_rule" in RULES


def test_completeness_check_names_what_a_script_leaves_out():
    from engine import complete as C
    assert "vehicles" in C.missing("# Work and business\n## Money\n")
    full = "\n".join("## " + words[0] for words in C.ASPECTS.values())
    assert C.missing(full) == []


def test_balance_check_flags_a_section_with_only_problems():
    from engine.complete import unbalanced
    bad = "## 3. Money\n**The challenge.** Savings leak.\n"
    good = "## 3. Money\n**The good.** Gains strong.\n**The challenge.** Savings leak.\n**Why.** Points.\n**How.** Buy property.\n"
    assert unbalanced(bad) and unbalanced(bad)[0][1] == ["the good", "why", "how"]
    assert unbalanced(good) == []


def test_pointy_flags_bullet_lists_and_passes_prose():
    from engine.complete import pointy
    assert pointy("---\ntitle: x\n---\n# PART 1\n- a\n- b\n- c\nOne line of prose.\n") is not None
    assert pointy("---\ntitle: x\n---\n# PART 1\nA paragraph that explains.\nAnother one.\n- one point\nMore prose.\nAnd more.\nStill more.\n") is None


def test_manglik_verdict_names_popular_count_when_lagna_count_is_clear():
    from engine.chart import build_chart
    from engine.analysis import View, manglik
    m = manglik(View(build_chart("1987-02-03", "06:28", 15.3333, 75.1333, "Asia/Kolkata")))
    assert m["classical_lagna"] is False
    assert m["verdict"].startswith("not present by the classical texts")


def test_balance_check_reads_top_level_headings_too():
    from engine.complete import unbalanced
    txt = "# Money\n**The good.** a\n**The challenge.** b\n**Why.** c\n# Father\n**The good.** a\n**The challenge.** b\n**Why.** c\n**How.** d\n"
    assert unbalanced(txt) == [("Money", ["how"])]


def test_register_mars_line_and_timing_line_agree_with_the_worksheet():
    """26 Dec 2026: the register said the Mars rule was 'present' for a chart the worksheet called clear by the texts, and
    still quoted the timing edge that two stranger samples had removed."""
    src = open("engine/findings.py", encoding="utf-8").read()
    assert "Mars placement counted for marriage is present" not in src
    assert "Mars rule for marriage: " in src and "at chance on two samples of strangers" in src


def test_balance_check_skips_the_document_title():
    from engine.complete import unbalanced
    good = "**The good.** a\n**The challenge.** b\n**Why.** c\n**How.** d\n"
    assert unbalanced("# Name - Reading\nBorn somewhere\n## Money\n" + good) == []
    assert unbalanced("# Name\n## Money\nonly text\n")


def test_balance_check_lets_a_part_heading_open_its_sections():
    from engine.complete import unbalanced
    good = "**The good.** a\n**The challenge.** b\n**Why.** c\n**How.** d\n"
    assert unbalanced("# PART 7. MONEY\n\n## Savings\n" + good + "# PART 8. HEALTH\n" + good) == []
    # an empty part with no sections, and a section inside a part that lacks the four, are still caught
    assert [h for h, _ in unbalanced("# PART 7. MONEY\n\n# PART 8. HEALTH\n" + good)] == ["PART 7. MONEY"]
    assert [h for h, _ in unbalanced("# PART 7. MONEY\n\n## Savings\nonly text\n# PART 8. HEALTH\n" + good)] == ["Savings"]
