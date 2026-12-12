"""check_grid.py - make_grid.py: the calendar layout, and that a new session never moves what is placed.

    python3 -I LIB_VectorMap/tests/check_grid.py

Builds the grid from maps/sessions, then again without the newest session (in a scratch folder), and compares.
Exit 1 when a check fails.
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import make_grid as mg  # noqa: E402

fails = 0


def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  got %r want %r" % (got, want)))


def lines(text, kinds=("plot", "block", "building")):
    return [l for l in text.splitlines() if l.split("\t")[0] in kinds]


full, sessions, dims = mg.build()
names = sorted(f for f in os.listdir(mg.SESSIONS) if f.endswith(".vmap"))
tmp = tempfile.mkdtemp()
try:
    for n in names[:-1]:
        shutil.copy(os.path.join(mg.SESSIONS, n), tmp)
    real = mg.SESSIONS
    mg.SESSIONS = tmp
    fewer, _, _ = mg.build()
    mg.SESSIONS = real
finally:
    shutil.rmtree(tmp)
old = set(lines(fewer))
new = set(lines(full))
check("a new session moves nothing placed (plots, blocks, buildings)", sorted(old - new)[:3], [])
check("every session has its plot", len(lines(full, ("plot",))), len(names))
days = lines(full, ("day",))
check("the calendar is whole weeks", len(days) % 7, 0)
check("the first cell is Monday 9 Nov at 0,0", days[0].split("\t")[1:6], ["2026-11-09", "0", "0", "0", "0"])
plots = [l.split("\t") for l in lines(full, ("plot",))]
check("no day has more than 6 sessions", max(int(p[3]) for p in plots) < 6, True)
# the owner's spacing (12 Dec): a building at least 3 letters wide, then a gap of the whole label to the next one
blds = [l.split("\t") for l in lines(full, ("building",))]
check("every building at least 3 letters wide", min(int(b[4]) for b in blds) >= 3 * mg.LETTER, True)
bad = 0
for sid in sorted({b[1] for b in blds}):
    here = [b for b in blds if b[1] == sid]
    for a, b in zip(here, here[1:]):
        fa, fb = float(a[3]) + int(a[4]) / 2, float(b[3]) + int(b[4]) / 2   # back edges line up in a row
        if abs(fa - fb) < 1:
            gap = (float(b[2]) - int(b[4]) / 2) - (float(a[2]) + int(a[4]) / 2)
            if gap + 1 < len(mg.label_of(a[6])) * mg.LETTER:
                bad += 1
check("the gap after a building is its repo's whole label", bad, 0)
check("no city overflows its plot", all(float(p[4]) <= float(b[2]) - int(b[4]) / 2 for p in plots for b in blds if b[1] == p[1]), True)
sys.exit(1 if fails else 0)
