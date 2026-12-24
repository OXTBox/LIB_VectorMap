# LIB_VectorMap

Our project's own work history drawn as a neon 3D city: one building for each piece of work, taller the longer it took.

<!-- PICTURE SLOT: screens/VectorMap_11292026.png (already in the repo) -->

**You need:** Windows. These OXTBox repos in one folder: this one, [LIB_DEV](https://github.com/OXTBox/LIB_DEV), [LIB_BIT](https://github.com/OXTBox/LIB_BIT) and [raylib-xtalk](https://github.com/OXTBox/raylib-xtalk) cloned under the folder name `xt3D_Raylib_Livecode_Bridge`. The `.exe` files are not signed: Windows will warn; choose "More info", then "Run anyway".

**Start it:**
1. Clone the four repos side by side.
2. Run `LIB_VectorMap/VectorMap.exe` (one day) or `LIB_VectorMap/VectorGrid.exe` (all sessions as a calendar).
3. Arrows turn, + and - zoom, V changes the view, L shows names, click a building for its details.

**Ask or report:** [Issues](https://github.com/OXTBox/LIB_VectorMap/issues) for bugs, [Discussions](https://github.com/orgs/OXTBox/discussions) for questions.

---

## More about this project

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

## Step 2 (11 Dec 2026): every working session on one calendar, joined by roads

- **Sessions:** `python3 -I tools/make_vectormap.py --sessions` lists the working sessions (a quiet spell of 3 hours
  in every repo ends one); `--all-sessions` freezes each finished one as `maps/sessions/<start>.vmap` (+ `INDEX.txt`).
  Run it at the start of every session, so branch names are kept before the branches are deleted. Names of deleted
  branches also come back from merge commits.
- **The grid:** `python3 -I tools/make_grid.py` writes `maps/grid.vgrid`: a calendar (a column a weekday, a row a week),
  a day's sessions on 3 x 2 plots in its cell. In a city (owner, 12 Dec) a building is at least 3 letters of its repo's
  label wide and the gap after it is the whole label, so the names can be read; no streets or roads are drawn.
  `tools/grid_svg.py` draws it from above as `maps/grid_top.svg` (no engine needed).
- **The card:** `LIB_DEV/VectorMap/Vibecode3D_Play_VectorGrid.livecodescript`; play it with `VectorGrid.exe` here or
  `Game_Player.exe VectorGrid`. N / P next / previous session, W the whole calendar, arrows / + - / V / L as in the day
  card, click a building for its line or another plot to go there. The labels are sized to the layout's letters.
- **Tests:** `tests/t_vectorgrid.txt` (stand-ins, 15 checks) and `tests/t_vectorgrid_player.txt` (real Engine 1, 9
  checks), both engines; `tests/play_grid_hidden.py` (Python engine: clicks, keys, pictures); `tests/check_table.py`
  now 14 checks (merge names, sessions, every commit in one session); `tests/check_grid.py` (8 checks: a new session moves nothing, the spacing rule).

## Where it goes next

The owner, after step 2 (12 Dec): "that's fine for now". Open: the frame rate in a real window, and the same spacing
in the one-day card. Step 1's direction stays: a way to SEE the work, not to order it.

## Licence

GPL-3.0 (see `LICENSE`), because the xTalk work here is built on the GPL-licensed LiveCode Community 9 engine. Copyright (c) 2026 xAction.

The Python files (`.py`) and other material that is not xTalk are also offered under the MIT licence, Copyright (c) 2026 xAction: you may use them under either licence.
