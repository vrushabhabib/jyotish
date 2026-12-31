"""Completeness check for a spoken script (Rule 25, owner's hard rule of 17 Nov 2026):
a reading is prepared for EVERY aspect of life before any voice sitting - never partly.

    python3 -m engine.complete SCRIPT.md

Prints the aspects the script does not cover and exits 1 if any is missing. An aspect counts as covered when one of
its words appears in a heading line (a line starting with '#' or a bold '**...**' label).

Rule 27 (owner's hard rule of 22 Nov 2026) - BALANCE: a reading is never a list of problems. Every life-area section
('## ' heading) must carry four labelled parts: **The good**, **The challenge**, **Why** (the chart reason in plain
words) and **How** (what to do with it). `--balance` (and the default run) reports sections missing any of them.
Sections that are not life areas (the honest note, method, tables, predictions, never-said) are exempt."""
from __future__ import annotations
import re, sys

ASPECTS = {
    "self and nature": ["yourself", "nature", "self"],
    "health (general only)": ["health"],
    "education and learning": ["education", "studies", "learning"],
    "work and business": ["work", "business"],
    "partners, staff and opponents": ["partners", "staff", "opponents", "disputes"],
    "money: earning, saving, spending": ["money"],
    "debts and loans": ["debt", "loan", "dues"],
    "investments and speculation": ["invest", "speculation"],
    "property and home": ["property", "home"],
    "vehicles": ["vehicle"],
    "inheritance": ["inheritance", "family wealth"],
    "father": ["father"],
    "mother": ["mother"],
    "brothers and sisters": ["brother", "sister", "sibling"],
    "friends and network": ["friends", "network"],
    "marriage and partner": ["marriage"],
    "children": ["children"],
    "abroad, travel and residence": ["abroad", "travel", "foreign"],
    "standing and name": ["standing", "name", "reputation"],
    "faith and inner life": ["faith", "inner life", "spiritual"],
    "later life": ["later life"],
    "the past, period by period": ["past"],
    "now": ["now"],
    "age by age ahead": ["age by age"],
    "best and hardest periods": ["best", "hardest"],
    "predictions on record": ["prediction"],
    "what the chart cannot say": ["cannot say", "never said"],
    # added 7 Dec 2026 - house subjects of BPHS 11-24 that had no heading of their own, and intimacy (12th house, 7th, Venus)
    "legal matters and disputes": ["legal", "litigation", "court"],
    "sudden events and hidden matters": ["sudden", "hidden matters", "obstacles"],
    "luck, fortune and mentors": ["luck", "fortune", "mentor"],
    "in-laws": ["in-law"],
    "courage, own effort and communication": ["courage", "own effort", "communication"],
    "intelligence, ideas and advice": ["intelligence", "ideas"],
    "speech, food and family values": ["speech", "food"],
    "elder siblings and wishes fulfilled": ["elder sibling", "wishes"],
    "sleep, private life and letting go": ["sleep", "private life", "letting go"],
    "looks and appearance": ["looks", "appearance"],
    "government and authority": ["government", "authority", "officials"],
    "intimacy and physical compatibility": ["intimacy", "physical compatibility"],
}


def missing(text):
    heads = []
    for l in text.splitlines():
        if l.lstrip().startswith("#"):
            heads.append(l.lower())
        else:
            m = re.match(r"\s*[-*]?\s*\*\*([^*]+)\*\*", l)          # a bold label opening a line: only the label counts
            if m: heads.append(m.group(1).lower())
    heads = " \n".join(heads)
    return [a for a, words in ASPECTS.items() if not any(w in heads for w in words)]


PARTS = {"the good": r"\*\*the good", "the challenge": r"\*\*the challenge", "why": r"\*\*why", "how": r"\*\*how"}
EXEMPT = ("said once", "honest", "method", "how this script", "checked", "predictions on record", "never said", "cannot say",
          "quick answers", "when", "the past", "age by age", "best and hardest", "right now", "the picture", "verdict", "in short",
          "at a glance", "how this was made", "period by period", "how this reading")


def unbalanced(text):
    """[(section heading, [missing parts])] for life-area sections lacking any of the four balance parts."""
    out, cur, body, top = [], None, [], False
    tops = re.findall(r"^# (.*)$", text, re.M)
    title = tops[0].strip() if len(tops) == 1 and re.search(r"^## ", text, re.M) else None
    def flush(before_sub=False):
        if cur is None: return
        if before_sub and top and not "".join(body).strip(): return   # "# PART n" that only opens "## " sections; they are judged themselves (31 Dec 2026)
        h = cur.lower()
        if any(e in h for e in EXEMPT): return
        if title is not None and cur == title: return      # the document's own title is not a life area (26 Dec 2026)
        b = "\n".join(body).lower()
        miss = [k for k, rx in PARTS.items() if not re.search(rx, b)]
        if miss: out.append((cur, miss))
    for l in text.splitlines():
        m = re.match(r"#{1,2} (.*)", l)       # top-level (# PART n) and second-level headings both open a section (fixed 15 Dec 2026)
        if m:
            flush(before_sub=l.startswith("## ")); cur, body, top = m.group(1).strip(), [], l.startswith("# ")
        elif cur is not None:
            body.append(l)
    flush()
    return out


def pointy(text, limit=0.20):
    """Rule 28 (24 Nov 2026): a written reading explains in prose, it does not list points.
    Returns the share of non-empty body lines (outside tables and front matter) that are bullets, if above limit, else None."""
    body = [l for l in text.split("\n---\n", 2)[-1].splitlines() if l.strip() and not l.lstrip().startswith(("|", "#"))]
    if not body: return None
    share = sum(1 for l in body if re.match(r"\s*([-*]|\d+\.)\s", l)) / len(body)
    return round(share, 2) if share > limit else None


def main(argv=None):
    argv = argv or sys.argv[1:]
    text = open(argv[0], encoding="utf-8").read()
    bal = unbalanced(text)
    if "--balance" not in argv:
        m = missing(text)
        if m:
            print("NOT COMPLETE - aspects with no heading in the script:"); [print("  -", a) for a in m]
        else:
            print(f"COMPLETE - all {len(ASPECTS)} aspects have a heading.")
    else:
        m = []
    if bal:
        print("NOT BALANCED (Rule 27) - sections missing The good / The challenge / Why / How:")
        for h, miss in bal: print(f"  - {h}: missing {', '.join(miss)}")
    else:
        print("BALANCED - every life-area section has the good, the challenge, why and how.")
    pt = pointy(text) if "--prose" in argv else None
    if pt is not None:
        print(f"TOO POINTY (Rule 28) - {int(pt*100)}% of lines are bullets; explain in prose (limit 20%).")
    elif "--prose" in argv:
        print("PROSE - the reading explains rather than lists.")
    if m or bal or pt is not None: sys.exit(1)


if __name__ == "__main__":
    main()
