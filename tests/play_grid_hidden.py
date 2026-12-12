"""play_grid_hidden.py - the VectorGrid card played hidden in the Python engine (xtalk_py), checked, pictured.

    ~/projects/xtalk_py/.venv/bin/python -I LIB_VectorMap/tests/play_grid_hidden.py [OUT_FOLDER]

Opens the xt3d bench host as play_hidden.py does and plays the grid card's file. Checks:
  1 the card starts with no script error and loads every session of maps/grid.vgrid
  2 a click on a building of the session you are on picks its line
  3 N goes to the next session, a click on another plot goes there
  4 W shows the whole calendar; no script errors
Pictures in OUT_FOLDER (default xtalk_py/run_files/vectorgrid): grid_open.png, grid_session.png,
grid_picked.png, grid_busy.png (the busiest session), grid_whole.png. Exit 1 when a check fails.
"""
import os
import sys

PROJECTS = os.path.expanduser("~/projects")
sys.path.insert(0, os.path.join(PROJECTS, "xtalk_py"))
from xtalk import session as S  # noqa: E402

CARD = os.path.join(PROJECTS, "LIB_DEV/VectorMap/Vibecode3D_Play_VectorGrid.livecodescript")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJECTS, "xtalk_py/run_files/vectorgrid")
os.makedirs(OUT, exist_ok=True)
GRID = os.path.join(PROJECTS, "LIB_VectorMap/maps/grid.vgrid")
plots = [l.split("\t") for l in open(GRID, encoding="utf-8") if l.startswith("plot\t")]
busiest = max(range(len(plots)), key=lambda i: int(plots[i][12])) + 1   # most buildings

real_is_game = S.is_game
S.is_game = lambda target: True
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))
    if not ok:
        fails.append(name)


s = S.Session("VectorGridNoSuchGame")
S.is_game = real_is_game
print("xbPlayFile:", s.rt.message(s.card, "xbPlayFile", [CARD, "VectorGrid"]))
s.frames(400)


def ev(expr):
    return s.eval(expr)


def do(line):
    ok, answer = s.step(line)
    if not ok:
        print("step failed:", line, "->", answer)
    return answer


def tap(k):
    do("hold " + k)
    s.frames(4)
    do("release " + k)
    s.frames(2)


def word(state, key):
    w = state.split()
    return w[w.index(key) + 1] if key in w else ""


state = ev("VGrid.State()")
print("state:", state)
check("starts and loads every session", word(state, "sessions") == str(len(plots)), state)
do("snap " + os.path.join(OUT, "grid_session.png"))

check("opens on the whole calendar", word(state, "whole") == "true", state)
do("snap " + os.path.join(OUT, "grid_open.png"))
# from the whole calendar: a click on the busiest session's plot goes there
xy = [round(float(v)) for v in ev("VGrid.PlotWhere(%d)" % busiest).split(",")]
do("click %d,%d" % tuple(xy))
s.frames(3)
state = ev("VGrid.State()")
check("a click on its plot goes to the busiest session (%s)" % plots[busiest - 1][1], word(state, "focus") == str(busiest), state)
do("snap " + os.path.join(OUT, "grid_busy.png"))
n = ev("VGrid.FirstHere()")
where = ",".join(str(round(float(v))) for v in ev("VGrid.Where(%s)" % n).split(","))
do("click " + where)
s.frames(3)
picked = ev("VGrid.Picked()")
check("click picks a building of the session", picked != "", picked[:120])
do("snap " + os.path.join(OUT, "grid_picked.png"))

tap("n")
state = ev("VGrid.State()")
check("N: next session", word(state, "focus") == str(busiest % len(plots) + 1), state)
tap("p")
state = ev("VGrid.State()")
check("P: back again", word(state, "focus") == str(busiest), state)
tap("n")
# the plot of the session two on, if it shows on the screen: a click there goes to it
target = (busiest + 1) % len(plots) + 1
pw = ev("VGrid.PlotWhere(%d)" % target)
if pw:
    xy = [round(float(v)) for v in pw.split(",")]
    if 0 < xy[0] < 1000 and 40 < xy[1] < 700:
        do("click %d,%d" % tuple(xy))
        s.frames(3)
        state = ev("VGrid.State()")
        check("click on a plot goes there", word(state, "focus") == str(target), state)
    else:
        print("INFO plot %d off the screen at %s: plot click not tried" % (target, pw))

tap("w")
s.frames(3)
state = ev("VGrid.State()")
check("W: whole calendar", word(state, "whole") == "true", state)
do("snap " + os.path.join(OUT, "grid_whole.png"))
errs = do("errors")
check("no script errors", errs == "none", errs[:300])
print(do("stats"))
s.close()
print("pictures in", OUT)
sys.exit(1 if fails else 0)
