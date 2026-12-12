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


def lines(text, kinds=("plot", "block", "building", "road")):
    return [l for l in text.splitlines() if l.split("\t")[0] in kinds]


full, sessions, roads, dims = mg.build()
names = sorted(f for f in os.listdir(mg.SESSIONS) if f.endswith(".vmap"))
tmp = tempfile.mkdtemp()
try:
    for n in names[:-1]:
        shutil.copy(os.path.join(mg.SESSIONS, n), tmp)
    real = mg.SESSIONS
    mg.SESSIONS = tmp
    fewer, _, _, _ = mg.build()
    mg.SESSIONS = real
finally:
    shutil.rmtree(tmp)
old = set(lines(fewer))
new = set(lines(full))
check("a new session moves nothing placed (plots, blocks, buildings, roads)", sorted(old - new)[:3], [])
check("every session has its plot", len(lines(full, ("plot",))), len(names))
days = lines(full, ("day",))
check("the calendar is whole weeks", len(days) % 7, 0)
check("the first cell is Monday 9 Nov at 0,0", days[0].split("\t")[1:7], ["2026-11-09", "0", "0", "0", "0"][:5] + [days[0].split("\t")[6]])
plots = [l.split("\t") for l in lines(full, ("plot",))]
check("no day has more than 6 sessions", max(int(p[3]) for p in plots) < 6, True)
check("every road has 4 or 6 points", {len(l.split("\t")[6].split()) for l in lines(full, ("road",))} <= {4, 6}, True)
sys.exit(1 if fails else 0)
