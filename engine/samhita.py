"""Samhita - world events and trade. Built 7 Dec 2026.

    python3 -m engine.samhita YEAR [--place LAT LON TZ]     (default place: New Delhi, the capital - PVR ch. 35)

  - Brihat Samhita ch. 41 (argha-kanda): by the Sun's sign, which goods to lay in and after how long they sell for gain.
  - Brihat Samhita ch. 19: the results of each planet as lord of the year. WHICH planet rules a year is not stated in what
    was read; the weekday lord at the Sun's entry into Aries (the solar new year) is used - our convention, flagged.
  - PVR ch. 35: mundane charts - the solar new year (Sun enters sidereal Aries) and the lunar new year (Sun-Moon
    conjunction with the Sun in Pisces), cast for the capital; the lunar chart is free of ayanamsa error.
Read through an agent from the GRETIL e-text (kb/sources/added-2026-12-07.md); several verses carry manuscript variants.
Nothing here is tested; trade guidance from it is tradition, never advice.
"""
from __future__ import annotations
import argparse, datetime as dt
from zoneinfo import ZoneInfo
from engine import ephemeris as E
from engine.chart import RASHI_NAMES

ARGHA = {   # Sun's sign -> (goods, when they sell for gain), BS 41.3-12 as read
    1: ("summer grain (store it)", "-"), 2: ("forest roots and fruit", "sell in the 4th month"),
    3: ("grain", "6th month"), 4: ("honey, oils, ghee, jaggery", "doubles in the 2nd month"),
    5: ("gold, gems, leather, armour, pearls", "5th month"), 6: ("animals (horses, camels)", "doubles in the 6th month"),
    7: ("textiles, gems", "doubles in six months"), 8: ("fruit, roots, gems", "doubles in two years"),
    9: ("saffron, conch, coral", "doubles in half a year"), 10: ("metal goods, grain", "doubles in one month"),
    11: ("not in the verses read", "-"), 12: ("roots, fruit, tubers", "half a year"),
}
YEAR_LORD = {   # BS 19 as read (agent summary of the verses)
    "Sun": "sparse crops, harsh sun, scant rain; armies and campaigns (19.1-3)",
    "Moon": "full waters, good grain and sugarcane, goodwill (19.5-6, 19.12)",
    "Mars": "fire and winds, robbery, scant rain, failed crops (19.7-9)",
    "Mercury": "artisans and skilled people prosper; trade and learning steady (19.10-11)",
    "Jupiter": "rich crops, cattle prosper, sacrifices and learning (19.13-15)",
    "Venus": "festivals and pleasures, good harvests (19.16-18)",
    "Saturn": "robbery, loss of cattle, disease, drought, crops decline (19.19-21)",
}
DAY_LORD = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
DELHI = (28.6139, 77.2090, "Asia/Kolkata")


def _ingress(year, target=0.0):
    lo = dt.datetime(year, 3, 25, tzinfo=dt.timezone.utc); hi = dt.datetime(year, 4, 25, tzinfo=dt.timezone.utc)
    f = lambda t: ((E.body("Sun", E.julday(t))[0] - target + 180) % 360) - 180
    for _ in range(45):
        m = lo + (hi - lo) / 2
        if f(m) < 0: lo = m
        else: hi = m
    return lo


def _lunar_new_year(year):
    t = _ingress(year) - dt.timedelta(days=32)
    for _ in range(40):                                     # first Sun-Moon conjunction with the Sun in Pisces
        el = (E.body("Moon", E.julday(t))[0] - E.body("Sun", E.julday(t))[0]) % 360
        if el > 350 or el < 0.2: break
        t += dt.timedelta(hours=max(1, (360 - el) / 13.0 * 24 * 0.5))
    lo, hi = t - dt.timedelta(days=2), t + dt.timedelta(days=2)
    g = lambda x: ((E.body("Moon", E.julday(x))[0] - E.body("Sun", E.julday(x))[0] + 180) % 360) - 180
    for _ in range(45):
        m = lo + (hi - lo) / 2
        if g(m) < 0: lo = m
        else: hi = m
    return lo


def _chart_at(t, lat, lon):
    pos = E.positions(E.julday(t), lat, lon)
    lag = int(pos["Lagna"]["lon"] // 30) + 1
    return lag, {p: (int(pos[p]["lon"] // 30) - lag + 1) % 12 + 1 for p in DAY_LORD + ["Rahu", "Ketu"]}


def year_view(year, lat=DELHI[0], lon=DELHI[1], tz=DELHI[2]):
    zi = ZoneInfo(tz); sol = _ingress(year); lun = _lunar_new_year(year)
    rise, _ = E.sun_times(E.julday(sol), lat, lon)
    wd = sol.astimezone(zi)
    if E.julday(sol) < rise: wd = wd - dt.timedelta(days=1)
    lord = DAY_LORD[(wd.weekday() + 1) % 7]
    sl, sh = _chart_at(sol, lat, lon); ll, lh = _chart_at(lun, lat, lon)
    months = []
    for m in range(1, 13):
        t = dt.datetime(year, m, 15, tzinfo=dt.timezone.utc); s = int(E.body("Sun", E.julday(t))[0] // 30) + 1
        months.append((t.strftime("%b %Y"), RASHI_NAMES[s - 1], ARGHA[s]))
    return {"solar": sol.astimezone(zi), "solar_lagna": RASHI_NAMES[sl - 1], "solar_houses": sh,
            "lunar": lun.astimezone(zi), "lunar_lagna": RASHI_NAMES[ll - 1], "lunar_houses": lh,
            "year_lord": lord, "year_lord_text": YEAR_LORD[lord], "months": months}


def markdown(year, lat=DELHI[0], lon=DELHI[1], tz=DELHI[2]):
    y = year_view(year, lat, lon, tz); f = lambda d: d.strftime("%d %b %Y %H:%M")
    L = [f"## Samhita view of {year} (built 7 Dec 2026; Brihat Samhita ch. 19, 41; PVR ch. 35; untested tradition)\n",
         f"Solar new year (Sun enters sidereal Aries): {f(y['solar'])}, {y['solar_lagna']} rising at the chosen capital.  ",
         f"Lunar new year (new Moon with the Sun in Pisces): {f(y['lunar'])}, {y['lunar_lagna']} rising.  ",
         f"Lord of the year: {y['year_lord']} (weekday lord at the solar new year - which planet rules is our convention). "
         f"Brihat Samhita 19 says of such a year: {y['year_lord_text']}.\n",
         "| Month | Sun in | Goods to lay in (BS 41) | When they sell for gain |", "|---|---|---|---|"]
    for m, s, (g, w) in y["months"]:
        L.append(f"| {m} | {s} | {g} | {w} |")
    L.append("\nPlanets by house in the solar new-year chart: " + ", ".join(f"{p} {h}" for p, h in y["solar_houses"].items()) + ".")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("year", type=int)
    ap.add_argument("--place", nargs=3, metavar=("LAT", "LON", "TZ"))
    a = ap.parse_args(argv)
    if a.place: print(markdown(a.year, float(a.place[0]), float(a.place[1]), a.place[2]))
    else: print(markdown(a.year))


if __name__ == "__main__":
    main()
