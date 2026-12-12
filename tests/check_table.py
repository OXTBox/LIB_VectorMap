"""check_table.py - make_vectormap.py on 29 Nov 2026, checked against what that day holds.

    python3 -I LIB_VectorMap/tests/check_table.py

Reads the real repos (and their reflogs, which say where each branch was made), so it only holds on
the machine where the work was done. Exit 1 when a check fails.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import make_vectormap as vm  # noqa: E402

rows = vm.build("2026-11-29", "16:55")   # the session before step 1 was built
fails = 0


def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  got %r want %r" % (got, want)))


def feats(repo):
    return {r["feature"]: r["colour"] for r in rows if r["concept"] == repo}


check("LIB_SCREENS: four branches + main", feats("LIB_SCREENS"),
      {"main": "green", "volumes": "gold", "options-memory": "gold", "options-menu": "gold", "pause-screen": "gold"})
check("xtalk_py: the handoff commit is main's, not field-align's",
      sorted((r["feature"], r["commits"]) for r in rows if r["concept"] == "xtalk_py"),
      [("field-align", 1), ("main", 2), ("play-pause", 2)])
check("42 commits in 9 repos", (sum(r["commits"] for r in rows), len({r["concept"] for r in rows})), (42, 9))
check("every line has every column", all(set(vm.COLUMNS) <= set(r) for r in rows), True)
check("no tab or newline inside a cell",
      any(("\t" in str(v) or "\n" in str(v)) for r in rows for v in r.values()), False)
check("next lots are white and 1 storey", {(r["colour"], r["height"]) for r in rows if r["feature"] == "next"}, {("white", 1)})

# names from merge commits: branches deleted after their merge come back (18 Nov had 29 "main" buildings)
day18 = {(r["concept"], r["feature"]): r["colour"] for r in vm.build("2026-11-18")}
check("18 Nov: LIB_MENU menu-steps back from its merge, gold", day18.get(("LIB_MENU", "menu-steps")), "gold")
check("18 Nov: LIB_EDITOR editor-cards back from its merge, gold", day18.get(("LIB_EDITOR", "editor-cards")), "gold")
check("18 Nov: more than 40 buildings", len(day18) > 40, True)
round13 = {(r["concept"], r["feature"]) for r in vm.build_span(*vm.day_span("2026-12-02"))}
check("'Merge round 13 (bridge-calls-13)' names bridge-calls-13", ("xtalk_py", "bridge-calls-13") in round13, True)
check("no building named 'round'", any(f == "round" for _, f in round13), False)

# working sessions: cut by a quiet spell, every commit in exactly one
ses = vm.find_sessions()
ids = [s["id"] for s in ses]
check("26 Nov 07:07 session runs past midnight", next((s["end"].strftime("%m-%d %H:%M") for s in ses
      if s["id"] == "2026-11-26_0707"), None), "11-27 01:56")
check("13 Nov holds 5 sessions", sum(1 for i in ids if i.startswith("2026-11-13")), 5)
everything = sum(1 for repo in vm.repos() for _ in vm.git(repo, "log", "--all", "--format=%H").split())
check("every commit (merges too) in exactly one session", sum(s["commits"] for s in ses), everything)
sys.exit(1 if fails else 0)
