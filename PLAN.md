# LIB_VectorMap: the plan (tube v1-01)

28 Nov 2026, Claude (Opus). Plan only, nothing built. From your note `About_Lib_VectorMap.txt` (27 Nov, 8:21 pm)
and your stack "Imagine this as 3D cities" (one card: your note in a field, and the ladder SESSION > CONCEPT >
Feature > SubSystem > ... > Options drawn as boxes with arrows stepping down to the left).

## In plain words

The whole LIB_ARRAY as one open black field seen from above, like a flying overseer. Every piece of work is a
building. **Height = time spent on it** (each bump of work adds a storey). **Nearness to 0,0,0 = how much it
matters now** (the Priority Tube's rank 1 stands at the centre). Labels float above it all: the project names,
and above them the big system each belongs to (Vibecode3D, xt3d / raylib-xtalk, Python, shared LIB_*).
Black glass, neon edges, LED windows: a city inside a computer, not a suburb.

The Priority Tube shows **what comes next**. The VectorMap shows **everything at once**: how big each thing
has grown, where the time went, what is waiting, what is blocked.

## Your ladder as a city

| Your level | In the city | What it comes from |
|---|---|---|
| SESSION | one whole city, saved as its own map (your "oh wow": each session city in its own game map). Flip through them like levels and watch the city grow | session logs (`~/projects/logs`), Claude's transcripts, the commits of that day |
| (system) | a **district**: a slice of the circle around 0,0,0, with its name floating highest: VIBECODE3D, XRAY / RAYLIB-XTALK, PYTHON, GAMES, SHARED LIB_* | Project Map zones (`LIB_DEV/ProjectMap/board.txt`) |
| CONCEPT | a **block** with a floating label (a LIB, a game, an app; a Tube item) | the 55 repos, the Tube's items (`items.txt`, `extra_items.txt`) |
| Feature | a **building** in the block | the Project Map's has / done / next lines, the Tube's bubbles |
| SubSystem | the building's **floors** in a different shade (engine part, library, tool it leans on) | the Project Map's `link:` lines |
| Issue | a **red beacon** on the roof (gone when fixed, a dim stub stays as history) | `LIB_SYSTEM/ISSUES` (34 tickets) |
| Analysis, Options, Tests | **rooftop greebles**: antennas (analysis docs), a fork of thin masts (options waiting for your choice), a lit ring (tests passing; red when failing) | PLAN / HANDOFF files, the questions in them, the test lists |

**My recommendation for the root:** SESSION, as you guessed. A session is the natural "save": one city map
per session, and the newest is the one you open. CONCEPT is then the first thing you see inside it.

## What kind of building (your question)

Keep it to the known knowns, a few clear kinds, shape by what the thing **is**, size by how **big** it is:

| Kind | Shape | Which things |
|---|---|---|
| Tower | tall, thin | engines and apps that grow by steady work: Vibecode3D, xt3d, xtalk_py, iGame3D XT |
| Arena | wide, low, a ring | games (LIB_GAMES, Comfy Games, Prompt & Glaze) |
| Library | long block with columns of light | knowledge: the corpus, LIB_LISTS, LIVECODE_FACTS, GAD |
| Warehouse | big footprint, flat | stored data: XTJSON harvests, BVH, raylib's examples |
| Factory | block with stacks (chimneys) | generators: translators, harvesters, make_*.py tools |
| Toolshed | small cube | utilities: LIB_BAT, small scripts |

- **Footprint** = how big the matter is (files / lines).
- **Height** = time spent (commits, plus the Tube's minutes when done). 1828 commits in 55 repos today.
- **Glow** = how recently it was touched (bright today, fading over a week).
- **Colour of the edges** = the Project Map's colours, so both maps speak one language: gold done, green works,
  white outline next, hot pink waits for your look, red blocked by something (a red string to YOU when it is
  "owner:").

## Where things stand on the ground

- **Districts** are slices of the circle (angle = system); **distance from the centre = Tube rank** (rank 1
  next to 0,0,0, the last ones at the edge). Things not in the Tube stand further out, by how long ago they
  were last touched. So the centre is always "now", and old finished work settles into the outer rings.
- Inside a slice, a concept's buildings stand on its own grid of lots (LIB_CITY's lots and streets), so the
  city keeps a steady grid that you can walk, fly or drive, as you asked.
- Every bump of time stays where it was put: a new session adds storeys and new lots, it never shuffles the
  old ones (LIB_CITY already works this way: a denser city keeps every building of the sparser one).

## The pieces we already have

- **LIB_CITY** (20 Nov; you have not opened it yet): the city as a height map (PGM, grey x 4 = height), lots,
  streets, the City Editor card, BOX / POST styles, ~20 fps at 425 buildings. The VectorMap writes the same
  PGM, so the City Editor can show it on day one.
- **Lean style** (lib_lean): clean outline-only walls: the neon-edges look, already measured fast.
- **LIB_SHADERS** (xRay): glow / bloom for the neon in the xt3d window.
- **The Project Map** (`board.txt` + `make_map.py`): the same data, in 2D. The VectorMap reads it; it does not
  replace it.
- **GAD** (Generic Any Data): the data between the steps is one plain table (one row a building), so any tool
  can read it.
- **xtpy / the Python window**: the third way to look at it, and how I can check the pictures myself.

## Steps (each one something you can look at)

1. **The data table** (Python, no 3D): `tools/make_vectormap.py` reads the Tube, the Project Map, ISSUES, git
   and the session logs, writes `maps/<session>.vmap` (one line a building: system, concept, feature, kind,
   footprint, height, glow, colour, beacons, label). A small text summary for you: the 10 tallest, the
   blocked ones.
2. **Onto the ground**: lay the table out (districts, rings, lots) and write a LIB_CITY PGM + a labels file.
   Open it in the City Editor as it is: the first look at the shape.
3. **The VectorMap card** (Vibecode3D, Engine 1): the city in Lean style + floating labels (system above
   project), fly camera (arrows, zoom, ISO / TOP / LOW like the City Editor). Click a building: its line from
   the table (and later: open its Tube bubble).
4. **Session cities**: one map per session in `maps/`, a slider or Page keys to step through them.
5. **Black glass and neon** in xRay (xt3d): dark glass faces, edge glow, LED windows by height, beacons pulsing.
6. **Walk / drive** at street level (later; the grid is made for it from step 2).

Steps 1 and 2 are about 2 hours of my work; step 3 about 3 hours.

## Questions for you (answered 28 Nov late: see "Your answers" at the end)

1. Root: SESSION, then CONCEPT? [yes: one city per session]
2. Distance from the centre: the Tube's rank, or what was touched most recently? [Tube rank; untubed things
   by age, further out]
3. First window: Vibecode3D card (Engine 1), or straight to xRay for the neon? [Vibecode3D card first, xRay at step 5]
4. Does the VectorMap become the Project Map's 3D view (one menu: 2D / 3D), or a separate app? [a separate
   app that reads the same board.txt; join them later if you like it]

## Your answers (28 Nov, late)

1. **Root:** first treat one session as a whole "game": iterate the city-from-data idea on that. A procedural
   geometry style may suit one library best: pick it and stick with it. Each city is then like a Unity prefab
   placed in the VectorMap's big-picture view.
2. **Distance:** distance from the centre DECIDES the Tube's order (not the other way round): a giant 3D spider
   web, with meals brought in to the MCP at the centre, seen in fly-through mode.
3. **Window:** Vibecode3D, neon treatment first.
4. **App:** its own app, in LIB_DEV. There may be a game in it some day; for now it is a tool.

What changes in the steps: step 1 makes ONE session's city (a "prefab") first; step 2 picks the procedural
style per library; the web layout (centre = MCP, distance = Tube order, moving a city changes the Tube) comes
after the first city looks right. The Vibecode3D card gets the neon look from the start (Lean style edges + glow
colours), xRay later.

## Progress

- **29 Nov 2026, step 1 built** (branch `prefab-city` in LIB_VectorMap, LIB_DEV, LIB_BAT; waits for your look):
  the table (`tools/make_vectormap.py`, `maps/2026-11-29.vmap`: 42 commits + 9 merges in 9 repos = 21 buildings +
  2 "next" lots) and the city card (LIB_DEV/VectorMap, played by `LIB_BAT/play_vectormap.bat`). The one style picked:
  every building a Lean box (foot, roof, corner posts), width = files, height = commits + lines, beacons = Tube ids /
  issues named. Blocks ordered by system (ENGINES at the back, SYSTEM in front), 3 lots a row. The spider-web
  layout and Tube order by distance stay for later, as you said.
- What step 1 did NOT reuse: LIB_CITY's library. Its buildings are coloured by height band, ours by the Project
  Map's colours, so the card lays out its own blocks and lots and only copies the City Editor's camera (ISO / TOP /
  LOW). Lean (lib_lean) draws every outline. Not measured yet: the frame rate in a real window (the Python engine
  steps at 30 a second, so its "30" says nothing).

## Your word after seeing step 1 (29 Nov 2026, evening)

"We are onto a fun way of perceiving the workflow. I would not say this is the way to organize what we are doing as
I first imagined. But visualizing all our sessions into a great game grid of adventurous passages is definitely going
to be wholesome."

What changes: the VectorMap is a way to SEE the work, not to ORDER it. The spider web where distance decides the Tube
order is dropped (the Tube keeps the order; its stamp, rev + hash, is in every table). The direction now: every session
a city like the 29 Nov one, all of them laid out as one big game grid of passages to fly or walk through.

## Owner, 30 Nov 2026: neighbourhoods first, the big map later
"VectorMap step 2 can wait a few more sessions before we start placing together in a big map, let's build our
neighborhoods session by session, then we'll have something to put into the map." So: each session can get its
own neighbourhood (a step-1 style table + city for that day); joining them into one grid of passages (tube
n-78f67f16, bottom of the Tube) comes after several exist.

## Step 2 plan: all our sessions as one game grid of passages (tube n-78f67f16, 11-12 Dec 2026)

Plan only, nothing built. Written by Claude (Opus) from your 29 Nov word ("a great game grid of adventurous
passages") and your 30 Nov word (neighbourhoods first, the big map later).

### Where we stand
- **One neighbourhood exists**: 29 Nov (`maps/2026-11-29.vmap`, the LIB_DEV/VectorMap card). None was added in
  the 12 days since. So your 30 Nov condition ("several neighbourhoods first") is not met yet.
- **What there is to draw from** (counted 11 Dec):
  - 58 repos, all on OXTBox (none is local-only, so no private repo would enter a map).
  - 2319 commits on 29 days, 11 Nov to 11 Dec (4 and 5 Dec had none). Busiest day: 18 Nov (243 commits).
    Quietest: 6 Dec (4 commits).
  - 147 Claude conversations over the same days, but only 5 saved session logs (two nights) in `~/projects/logs`.
  - So the **commits are the source**: every day has them. The logs and conversations can add names and
    words later. They are too few to build on.
- **Size of each neighbourhood**: the step-1 tool, run on every day today, gives 474 buildings in all. The
  smallest day has 2 (6 Dec), the largest 47 (20 Nov), and most days have 10 to 30.

### A trap found while counting: old days come out flat
The tool names a building after the branch its commits were made on. Since we delete branches after every
merge, the older days now show **one building a repo**, all named "main". 18 Nov had 243 commits but gives only
29 buildings, and most should have been gold (merged) instead of green. Today's day is fine, but it goes
flat the moment its branches are merged and deleted.
- Fix 1 (small): **freeze each day's table that night** (`maps/<day>.vmap`, committed). The 29 Nov table is
  already frozen, and remaking it today gives the same buildings plus that evening's later commits. Nothing changed.
- Fix 2 (for the past days): read the **264 merge commits**. A merge's second side holds the branch's commits,
  and its message usually names it ("Merge game-notes ..."). That gives most old branches back. Branches
  merged with no merge commit (fast-forward) stay "main".

### What a passage is
A passage joins two neighbourhoods, and it is made from what the tables already hold:
- **Thread**: the same concept (repo) worked on two days in a row, or across a gap. It is a road from its block in one
  neighbourhood to its block in the next. Long-running work (xtalk_py, LIB_GIF) becomes a long avenue you can
  follow through the weeks.
- **Branch**: a branch made on one day and merged on a later one. A bridge, gold once merged, hot pink while it waits.
- **Tube id**: the same bubble (p1-28, x1-16 ...) named in commits of two days. A thin lit cable overhead.
- **Day to day**: every neighbourhood has a gate to the next day's, so the whole grid can be walked in date order.
Passages carry no new data. They only show what the commits already say.

### How the neighbourhoods join into one grid
- **A calendar grid**: a row a week, a column a weekday (Mon..Sun). 11 Nov to 11 Dec fills 5 rows. Every day keeps
  its cell forever: a new day adds a cell, nothing already placed moves (your rule from 28 Nov).
- **One cell size for all**: a cell is big enough for the largest day (47 buildings, about 4 x 4 blocks). A
  small day stands in the middle of its cell with an open plaza round it. A day with no commits (4-5 Dec) is a
  dark empty cell that a passage crosses without stopping.
- **Streets between cells** are the passages above. A concept keeps the **same side of its cell** every day
  (engines at the back, system in front, as in step 1), so a thread runs straight along a row.
- **Week labels** float over each row ("week of 16 Nov"), day labels over each cell, as the system labels
  float over a city today.

### Speed (not measured)
One 23-building city showed 7 fps in one view on 29 Nov (your note), and 474 buildings at once is ~20 times
that. So the plan draws **only the cell you are in and its neighbours in full**. Far cells are one dim outline
block each (gCullMode and Lean style already do the hiding and the outlines). Whether that is fast enough is
untested; the first build step measures it.

### Steps (when you say go)
1. Freeze-tonight habit + the merge-commit reading (Fix 1 and 2) in `make_vectormap.py`. About 1 hour.
2. Tables for all 29 days (`maps/`), and a one-page summary for you: buildings a day, the longest threads. About 30 min.
3. `tools/make_grid.py`: the calendar layout + passages as one plain table (`maps/grid.vgrid`). About 1 hour.
4. The card: the grid in the VectorMap card, near cells in full, far cells as outlines, fly over it, and the
   Page keys go day to day. About 3 hours, with a frame-rate measurement in a real window.

### Questions for you (my recommendation with each)
1. **A neighbourhood = a calendar day, or a working session?** Night runs cross midnight (19-20 Nov).
   *Recommend: a calendar day.* Every commit has one, and a night run just becomes a passage into the next day.
2. **Make the neighbourhoods first, as you said 30 Nov, or start the grid now?** *Recommend: make all 29 day tables
   now (steps 1-2, about 1.5 hours, no 3D work). They come from git, so they need no session by session building, and
   the old ones get flatter every week we wait.* Then look at two or three of them in the card before the grid (step 3-4).
3. **Calendar grid (a row a week) or one long line of days?** *Recommend: the calendar grid.* It stays compact,
   weeks read at a glance, and a line of 29+ cities gets too long to fly.
4. **Which passages to draw first?** *Recommend: threads (same repo on the next day) only.* Branch bridges and
   Tube cables come once the threads look right, so the first look is not a tangle.

### Your answers (11 Dec, night)
1. **A working session**, not a calendar day.
2. **Make all the maps now.**
3. **Let's see the calendar approach.**
4. **Roads first.**

What that became:
- **A working session = a run of commits (any repo) with no quiet spell of 3 hours or more.** My choice of 3 hours.
  2 hours would give 69 sessions and 4 hours 44. With 3 hours there are 53 sessions from 11 Nov to 11 Dec:
  1 to 5 a day, some crossing midnight (26 Nov 07:07 to 27 Nov 01:56), the shortest 1 commit, the longest 20 hours.
  So "all 29 maps" became 53 session maps.
- `tools/make_vectormap.py --sessions` lists them, `--all-sessions` freezes every finished one not frozen yet
  (`maps/sessions/<start>.vmap` + `INDEX.txt`), `--session ID` one. The session still running is skipped.
  **Habit: run `--all-sessions` at the start of each session** so yesterday's names are kept before its branches go.
- Branch names come back from merge commits ("Merge game-notes ...", "Merge round 13 (bridge-calls-13)").
  18 Nov now has 46 buildings instead of 29 "main" ones.
- Every commit is in exactly one session (checked: 2056 commits, the same as in all the repos).
- Known limits: a past map's red (open issue) uses today's issue list. A pink (waits for your look) stays pink
  in a frozen map after a later merge. The header's Tube stamp is the one on the day the map was frozen.
  Past maps have no white "next" lots: today's board does not say what was next back then.

### Built (11 Dec, night; branch `grid-plan` in LIB_VectorMap and LIB_DEV, waits for your look)
- Steps 1 to 4 of the plan above: the sessions frozen, the grid table (`tools/make_grid.py`), the card
  (`LIB_DEV/VectorMap/Vibecode3D_Play_VectorGrid.livecodescript`, `VectorGrid.exe`). Roads only, as you said.
- 52 sessions, 654 buildings, 385 road pieces, 5 weeks. The longest roads: LIB_SYSTEM (37 sessions), LIB_DEV (33),
  LIB_GAMES (28), the xt3d bridge (27), xtalk_py (26).
- Speed, measured headless in Engine 1 while turning (30 frames, no window): the day card 8 ms a frame, the grid
  55 ms on the busiest session (20 Nov 04:13) and 46 ms over the whole calendar (74-80 before two cuts: block outlines
  only on the day you are on, shared road points and lines). Of the 46: roads ~8, day cells ~9, sticks ~11, the rest
  (labels, the session's city) ~18. **Not measured in a real window yet**, where drawing costs more.
- Stable: the anchor day (Mon 9 Nov), the plot size (10800) and the lanes (by first appearance) are fixed, so a new
  session moves nothing already placed (tests/check_grid.py checks it).
- It opens on the whole calendar; a click on a session's plot goes there.
- Seen in the Python engine's pictures: a plot is as big as the biggest city (20 Nov 04:13, 46 repos: the
  "get everything" script touched every repo), so most cities are small in a big plot.

### Your look (12 Dec) and what changed
"The roads have an interesting aesthetic but they aren't helping convey information, and they are killing the
frame rate." So:
- **Roads gone** (table and card).
- **Neighbourhoods closer**: a plot is 5000 x 4000 (was 10800 x 10800), 600 between plots, 1500 between days; the
  whole calendar is 122400 x 49000 (was 313200 x 150000).
- **Buildings further apart, by the name**: a building is at least 3 letters of its repo's label wide (a letter =
  60 world units); after it a gap as wide as the whole label, so LIB_PUBLIC stands further from its neighbour than
  LIB_GIF. Rows end at 5000 wide, so the "streets" are only the distances and do not line up. No block outlines.
- **Labels sized to the layout**: the repo name starts at its first building's front corner, its letters exactly a
  layout letter wide on the screen, so it fits the gap; gone when a letter is under 4 pixels.
- Speed headless while turning: 35-37 ms a frame on the busiest session, 26-27 over the whole calendar (with roads:
  46-55; the day card: 8). Still not measured in a real window.
