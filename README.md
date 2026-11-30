# LIB_VectorMap

![VectorMap, 29 Nov 2026: one day's work as a neon city](screens/VectorMap_11292026.png)

The LIB_ARRAY as a 3D vector city: every piece of work a building, height = time spent, nearness to 0,0,0 =
priority now. The plan: `PLAN.md` (28 Nov 2026, with the owner's answers). Source: the owner's note and his sketch
stack "Imagine this as 3D cities" (in `LIB_LLMOUT/Read/LIB_VectorMap/`).

## Step 1 (29 Nov 2026): one session as a prefab city

- **The table:** `python3 -I tools/make_vectormap.py --day 2026-11-29 [--until 16:55]` writes `maps/<day>.vmap`
  (one tab-separated line a building; the script's header says every column and the colour rule) and prints a
  summary. Standard library only; reads git (every repo under ~/projects), the Project Map board, the Tube, ISSUES.
  A branch's commits are found from its reflog ("Created from"), so fast-forward merges keep their branch names.
- **The city:** `LIB_DEV/VectorMap/Vibecode3D_Play_VectorMap.livecodescript`, a Vibecode3D (Engine 1) card. Play it
  with `VectorMap.exe` here (a Game Player copy named after the game: its name says what to play; it finds the
  projects folder above itself), or `Game_Player.exe VectorMap`. One block a repo, one building a branch, Lean
  style outlines (LIB_BIT lib_lean) in the Project Map colours; arrows / + - / V (ISO, TOP, LOW) / L (names);
  click a building for its line of the table.
- **Tests:** `tests/check_table.py` (the table, 6 checks), `tests/t_vectormap.txt` (the card on both headless
  engines with the engine stand-ins, 9 checks: `OXT-BEYOND/tests/oxt_headless.py --engine both`),
  `tests/t_vectormap_player.txt` (the card opened as `Game_Player.exe VectorMap` opens it, real Engine 1, both
  headless engines, 8 checks), `tests/play_hidden.py` (the card in the Python engine through the xt3d bench host: a real camera, a click on a
  building, pictures; run with `xtalk_py/.venv/bin/python -I`).

## Where it goes next

The owner, after step 1: not a way to order the work, but a way to SEE it: all our sessions as one great game
grid of adventurous passages (PLAN.md).

## Licence

GPL-3.0 (see `LICENSE`), because the xTalk work here is built on the GPL-licensed LiveCode Community 9 engine. Copyright (c) 2026 xAction.

The Python files (`.py`) and other material that is not xTalk are also offered under the MIT licence, Copyright (c) 2026 xAction: you may use them under either licence.
