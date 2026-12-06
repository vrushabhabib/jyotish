"""Checks for engine/dashas_bphs.py (built 7 Dec 2026) against PVR's printed tables and examples and BPHS totals."""
from engine.dashas_bphs import narayana_order, drig_order, _kendra_order, STAR_DASHAS, sign_aspects, star_dasha
from engine.chart import build_chart

T = {'Ar': 1, 'Ta': 2, 'Ge': 3, 'Cn': 4, 'Le': 5, 'Vi': 6, 'Li': 7, 'Sc': 8, 'Sg': 9, 'Cp': 10, 'Aq': 11, 'Pi': 12}
TABLE40 = '''Ar: N Ar Ta Ge Cn Le Vi Li Sc Sg Cp Aq Pi | S same | K Ar Pi Aq Cp Sg Sc Li Vi Le Cn Ge Ta
Ta: N Ta Sg Cn Aq Vi Ar Sc Ge Cp Le Pi Li | S Ta Ge Cn Le Vi Li Sc Sg Cp Aq Pi Ar | K Ta Li Pi Le Cp Ge Sc Ar Vi Aq Cn Sg
Ge: N Ge Aq Li Vi Ta Cp Sg Le Ar Pi Sc Cn | S Ge Cn Le Vi Li Sc Sg Cp Aq Pi Ar Ta | K Ge Li Aq Pi Cn Sc Sg Ar Le Vi Cp Ta
Cn: N Cn Ge Ta Ar Pi Aq Cp Sg Sc Li Vi Le | S Cn Le Vi Li Sc Sg Cp Aq Pi Ar Ta Ge | K same
Le: N Le Cp Ge Sc Ar Vi Aq Cn Sg Ta Li Pi | S Le Vi Li Sc Sg Cp Aq Pi Ar Ta Ge Cn | K Le Pi Li Ta Sg Cn Aq Vi Ar Sc Ge Cp
Vi: N Vi Cp Ta Ge Li Aq Pi Cn Sc Sg Ar Le | S Vi Li Sc Sg Cp Aq Pi Ar Ta Ge Cn Le | K Vi Ta Cp Sg Le Ar Pi Sc Cn Ge Aq Li
Li: N Li Sc Sg Cp Aq Pi Ar Ta Ge Cn Le Vi | S same | K Li Vi Le Cn Ge Ta Ar Pi Aq Cp Sg Sc
Sc: N Sc Ge Cp Le Pi Li Ta Sg Cn Aq Vi Ar | S Sc Sg Cp Aq Pi Ar Ta Ge Cn Le Vi Li | K Sc Ar Vi Aq Cn Sg Ta Li Pi Le Cp Ge
Sg: N Sg Le Ar Pi Sc Cn Ge Aq Li Vi Ta Cp | S Sg Cp Aq Pi Ar Ta Ge Cn Le Vi Li Sc | K Sg Ar Le Vi Cp Ta Ge Li Aq Pi Cn Sc
Cp: N Cp Sg Sc Li Vi Le Cn Ge Ta Ar Pi Aq | S Cp Aq Pi Ar Ta Ge Cn Le Vi Li Sc Sg | K same
Aq: N Aq Cn Sg Ta Li Pi Le Cp Ge Sc Ar Vi | S Aq Pi Ar Ta Ge Cn Le Vi Li Sc Sg Cp | K Aq Vi Ar Sc Ge Cp Le Pi Li Ta Sg Cn
Pi: N Pi Cn Sc Sg Ar Le Vi Cp Ta Ge Li Aq | S Pi Ar Ta Ge Cn Le Vi Li Sc Sg Cp Aq | K Pi Sc Cn Ge Aq Li Vi Ta Cp Sg Le Ar'''


def _seq(words): return [T[w] for w in words.split()]


def test_narayana_matches_pvr_table_40():
    for line in TABLE40.splitlines():
        seed, rest = line.split(':'); n, s, k = [p.strip() for p in rest.split('|')]
        N = _seq(n[2:]); S = N if s == 'S same' else _seq(s[2:]); K = S if k == 'K same' else _seq(k[2:])
        assert narayana_order(T[seed], 'normal') == N, seed
        assert narayana_order(T[seed], 'saturn') == S, seed
        assert narayana_order(T[seed], 'ketu') == K, seed


def test_drig_order_pvr_example_80_libra_lagna():
    assert drig_order(T['Li']) == _seq('Ge Vi Sg Pi Cn Ta Aq Sc Le Ar Cp Li')


def test_drig_order_pvr_example_82_aquarius_lagna():
    assert drig_order(T['Aq']) == _seq('Li Aq Ta Le Sc Cp Ar Cn Sg Pi Ge Vi')


def test_kendradi_examples():
    assert _kendra_order(T['Ge'], True) == _seq('Ge Vi Sg Pi Cn Li Cp Ar Le Sc Aq Ta')
    assert _kendra_order(T['Ta'], False) == _seq('Ta Aq Sc Le Ar Cp Li Cn Pi Sg Vi Ge')
    assert _kendra_order(T['Cp'], False) == _seq('Cp Li Cn Ar Sg Vi Ge Pi Sc Le Ta Aq')   # Sudasa Ex 77


def test_sign_aspects():
    assert sign_aspects(T['Ar']) == [5, 8, 11]          # Ar aspects Le, Sc, Aq (not Ta)
    assert sign_aspects(T['Ta']) == [4, 7, 10]          # Ta aspects Cn, Li, Cp (not Ar)
    assert sign_aspects(T['Ge']) == [6, 9, 12]


def test_star_dasha_totals_bphs():
    want = {"Shodashottari": 116, "Dwadashottari": 112, "Panchottari": 105, "Shatabdika": 100,
            "Chaturashiti": 84, "Dwisaptati": 72, "Shashtihayani": 60, "Shattrimshat": 36}
    for n, tot in want.items():
        assert sum(STAR_DASHAS[n][2]) == tot, n


def test_star_dasha_subperiods_fill_period():
    c = build_chart('1987-02-03', '06:28', 15.35, 75.13, 'Asia/Kolkata')
    for n in STAR_DASHAS:
        p = star_dasha(c, n)["periods"][1]
        assert abs((p["subs"][-1]["to"] - p["to"]).total_seconds()) < 86400 * 2, n
