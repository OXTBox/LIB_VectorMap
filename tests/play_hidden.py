"""play_hidden.py - the VectorMap card played hidden in the Python engine (xtalk_py), checked, pictured.

    ~/projects/xtalk_py/.venv/bin/python -I LIB_VectorMap/tests/play_hidden.py [OUT_FOLDER]

The xtpy command line only finds games in LIB_GAMES, so this opens the xt3d bench host the same way
(xtalk/session.py) and plays the card's file with the host's xbPlayFile. Checks:
  1 the card starts with no script error and draws the table's buildings
  2 a click on a known building's screen point picks that building's line of the table
  3 a click on empty sky clears the pick
  4 the keys turn the camera, V changes the view, L hides the names
Pictures: city_iso.png, city_picked.png, city_top.png in OUT_FOLDER (default: the scratch folder of
the xtpy run). Exit 1 when a check fails.
"""
import os
import sys

PROJECTS = os.path.expanduser("~/projects")
sys.path.insert(0, os.path.join(PROJECTS, "xtalk_py"))
from xtalk import session as S  # noqa: E402

CARD = os.path.join(PROJECTS, "LIB_DEV/VectorMap/Vibecode3D_Play_VectorMap.livecodescript")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJECTS, "xtalk_py/run_files/vectormap")
os.makedirs(OUT, exist_ok=True)

# open the host as for a game, but play our file instead of a LIB_GAMES name
real_is_game = S.is_game
S.is_game = lambda target: True


fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))
    if not ok:
        fails.append(name)


# Session() sends xbPlayGame <target> at once: send it to a name that does not exist, then play the file
s = S.Session("VectorMapNoSuchGame")
S.is_game = real_is_game
ans = s.rt.message(s.card, "xbPlayFile", [CARD, "VectorMap"])
print("xbPlayFile:", ans)
s.frames(400)   # the loading screen first


def ev(expr):
    return s.eval(expr)


def do(line):
    ok, answer = s.step(line)
    if not ok:
        print("step failed:", line, "->", answer)
    return answer


def tap(k):
    """a key held for 4 frames: a one-frame tap (16 ms) can fall between two game steps (33 ms)"""
    do("hold " + k)
    s.frames(4)
    do("release " + k)
    s.frames(2)


state = ev('VMap.State()')
print("state:", state)
check("starts and reads the table", "buildings 23" in state and "blocks 9" in state, state)
print("errors:", do("errors"))
do("snap " + os.path.join(OUT, "city_iso.png"))

n = ev('VMap.Find("LIB_SCREENS", "options-menu")')
where = ",".join(str(round(float(v))) for v in ev("VMap.Where(%s)" % n).split(","))
print("LIB_SCREENS / options-menu is building", n, "at", where)
do("click " + where)
s.frames(3)
picked = ev("VMap.Picked()")
check("click picks the building under it", "LIB_SCREENS\toptions-menu" in picked, picked[-160:])
do("snap " + os.path.join(OUT, "city_picked.png"))

do("click 5,5")
s.frames(3)
check("click on the sky clears the pick", ev("VMap.Picked()") == "")

before = ev("VMap.State()")
do("hold left")
s.frames(20)
do("release left")
tap("v")
tap("l")
after = ev("VMap.State()")
print("after keys:", after)
check("keys turn, change view, show names", "view 2" in after and "names true" in after and before != after)
do("snap " + os.path.join(OUT, "city_top.png"))
errs = do("errors")
check("no script errors", errs == "none", errs[:300])
print(do("stats"))
s.close()
print("pictures in", OUT)
sys.exit(1 if fails else 0)
