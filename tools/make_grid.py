"""make_grid.py - every working session's city on one calendar grid (VectorMap step 2).

    python3 -I tools/make_grid.py              writes maps/grid.vgrid from maps/sessions/*.vmap, prints a summary
    python3 -I tools/make_grid.py --out -      the table on stdout

The owner's answers of 11 Dec: a neighbourhood is a WORKING SESSION; show them on a CALENDAR. 12 Dec, after his
look: no roads (no information, and they cost the frame rate); neighbourhoods closer together, buildings further
apart, so the labels can be read.

The calendar: a column a weekday (Monday first), a row a week (the first week at the top). Every day is a cell of
3 x 2 plots, one plot a session of that day in time order (a session belongs to the day it started; 13 Nov has the
most: 5). A day with no session is an empty cell. A new session only fills the next plot: nothing placed ever moves
(the anchor day and the plot size are fixed; a bigger city overflows its plot, it is not resized).

A city inside its plot (owner, 12 Dec): buildings in rows, repos in system order then by name, a repo's buildings
side by side. A building is at least 3 letters of its repo's label wide; after it comes a gap as wide as the
whole label (LETTER world units a letter), so LIB_PUBLIC stands further from its neighbour than LIB_GIF. A row ends
at ROW_W; the next row starts below. No streets are drawn: they are the distances between things.

Coordinates as the card uses them: x to the right, z up the map (the first week has the largest z), y down is up
(the card draws at y = 0 and storeys at -y). Lines of the table (tab-separated, first item = kind):
  grid      plotW  plotD  cellW  cellD  weeks  first-monday  sessions  buildings  letter
  day       date  col  row  x0  z0  x1  z1  sessions  label           (a calendar cell; x0,z0 its low corner)
  plot      id  date  slot  x0  z0  x1  z1  cx  cz  commits  buildings  repos  tallest  start  end
  block     id  repo  system  lx  lz  buildings   (where the repo's label starts: the left front corner of its first building)
  building  id  x  z  side  then the session table's columns (system concept feature kind footprint height glow
            colour beacons label commits lines last note)
"""
import argparse
import math
import os
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SESSIONS = os.path.join(HERE, "maps", "sessions")

SYSTEMS = ["ENGINES", "GAMES", "BLOCKS", "TOOLS", "SYSTEM"]
# the grid's own
PLOTS_ACROSS, PLOTS_DEEP = 3, 2
# fixed for good, so a new session never moves what is placed (a bigger city overflows its plot, it is not resized)
ANCHOR = "2026-11-09"  # the Monday of the first session's week: the calendar's top left cell stands at x 0, z 0
LETTER = 60          # a letter of a label, in world units (the card sizes its labels to this)
ROW_W = 5000         # a city's rows end here
PLOT_W, PLOT_D = 5000, 4000  # the deepest city so far: 3960 (20 Nov 04:13, 46 repos)
ROW_GAP = 4 * LETTER # between two rows of buildings: room for the labels
PLOT_GAP = 600       # between two plots of a day
AVENUE = 1500        # between two days (and two weeks)
SHORT = {"xt3D_Raylib_Livecode_Bridge": "XT3D BRIDGE"}   # as the card shows it (kShort)


def lc_round(x):
    """LiveCode's round: halves away from zero"""
    return int(math.floor(x + 0.5)) if x >= 0 else -int(math.floor(-x + 0.5))


def read_session(path):
    cols, rows, head = None, [], ""
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("# system"):
            cols = line[2:].split("\t")
            continue
        if line.startswith("# VectorMap table"):
            head = line
        if not line or line.startswith("#") or not cols:
            continue
        f = line.split("\t")
        rows.append(dict(zip(cols, f + [""] * (len(cols) - len(f)))))
    return cols, rows, head


def label_of(repo):
    """the repo's label as the card shows it"""
    return SHORT.get(repo, repo.replace("_", " ").upper())


def side_of(row):
    """a building's width: at least 3 letters, wider for more files changed (as the day card: kLot * 0.42 .. 0.90)"""
    try:
        f = int(row["footprint"])
    except ValueError:
        f = 1
    return max(3 * LETTER, round(400 * (0.42 + 0.08 * min(f, 6))))


def city_layout(rows):
    """buildings in rows (see the header): blocks {repo: system, lx, lz, buildings}, each row's x, z (its middle)
    and side, around the city's middle; and the city's width and depth"""
    rows.sort(key=lambda r: (SYSTEMS.index(r["system"]) if r["system"] in SYSTEMS else 9, r["concept"].lower()))
    x, z, row_max = 0, 0, 0
    placed = []
    for r in rows:
        side = side_of(r)
        gap = len(label_of(r["concept"])) * LETTER
        if x > 0 and x + side > ROW_W:
            z -= row_max + ROW_GAP
            x, row_max = 0, 0
        placed.append((r, x, z, side))
        x += side + gap
        row_max = max(row_max, side)
    w = max([px + sd for _, px, _, sd in placed] + [0])
    d = -z + row_max
    blocks = {}
    for r, px, pz, side in placed:
        # middle of the city at 0,0: x from 0..w, z from 0 (first row's back edge) down to -d
        r["side"] = side
        r["x"] = px + side / 2 - w / 2
        r["z"] = pz - side / 2 + d / 2
        b = blocks.setdefault(r["concept"], {"system": r["system"], "buildings": 0,
                                            "lx": px - w / 2, "lz": pz - side + d / 2})
        b["buildings"] += 1
    return blocks, w, d


def monday(d):
    return d - timedelta(days=d.weekday())


def build():
    names = sorted(f for f in os.listdir(SESSIONS) if f.endswith(".vmap"))
    if not names:
        sys.exit("no session maps: run tools/make_vectormap.py --all-sessions first")
    cols = None
    sessions = []
    for name in names:
        c, rows, head = read_session(os.path.join(SESSIONS, name))
        cols = cols or c
        rows = [r for r in rows if r.get("feature") != "next"]
        sid = name[:-5]
        start = datetime.strptime(sid, "%Y-%m-%d_%H%M")
        end = head.split(" - ")[1].split(")")[0] if " - " in head else ""
        blocks, w, d = city_layout(rows)
        sessions.append({"id": sid, "start": start, "end": end, "rows": rows, "blocks": blocks, "w": w, "d": d})
    plot_w, plot_d = PLOT_W, PLOT_D
    for s in sessions:
        if s["w"] > plot_w or s["d"] > plot_d:
            print("note: %s (%dx%d) overflows its plot (%dx%d)" % (s["id"], s["w"], s["d"], plot_w, plot_d), file=sys.stderr)
    cell_w = PLOTS_ACROSS * plot_w + (PLOTS_ACROSS - 1) * PLOT_GAP
    cell_d = PLOTS_DEEP * plot_d + (PLOTS_DEEP - 1) * PLOT_GAP
    first = datetime.strptime(ANCHOR, "%Y-%m-%d").date()
    last = sessions[-1]["start"].date()
    weeks = (last - first).days // 7 + 1
    total_w = 7 * cell_w + 6 * AVENUE
    total_d = weeks * cell_d + (weeks - 1) * AVENUE

    def cell_corner(day):
        col = day.weekday()
        row = (day - first).days // 7
        x0 = col * (cell_w + AVENUE)
        z0 = -row * (cell_d + AVENUE)          # later weeks further down the map
        return col, row, x0, z0

    # plots: a day's sessions in time order, left to right, top row first
    by_day = {}
    for s in sessions:
        day = s["start"].date()
        slot = len(by_day.setdefault(day, []))
        if slot >= PLOTS_ACROSS * PLOTS_DEEP:
            sys.exit("more than %d sessions on %s: the day cell needs more plots" % (PLOTS_ACROSS * PLOTS_DEEP, day))
        by_day[day].append(s)
        col, row, x0, z0 = cell_corner(day)
        sx, sz = slot % PLOTS_ACROSS, slot // PLOTS_ACROSS
        s["slot"], s["col"] = slot, col * PLOTS_ACROSS + sx                  # global plot column / row
        s["prow"] = row * PLOTS_DEEP + sz
        s["x0"] = x0 + sx * (plot_w + PLOT_GAP)
        s["z0"] = z0 + (PLOTS_DEEP - 1 - sz) * (plot_d + PLOT_GAP)
        s["cx"], s["cz"] = s["x0"] + plot_w / 2, s["z0"] + plot_d / 2
        # the plot's right avenue and lower street (middle of the gap)
        right_gap = PLOT_GAP if sx < PLOTS_ACROSS - 1 else AVENUE
        low_gap = PLOT_GAP if sz < PLOTS_DEEP - 1 else AVENUE
        s["avenue"], s["avenue_w"] = s["x0"] + plot_w + right_gap / 2, right_gap
        s["street"], s["street_w"] = s["z0"] - low_gap / 2, low_gap

    out = []
    nb = sum(len(s["rows"]) for s in sessions)
    out.append("# VectorMap grid, made %s by LIB_VectorMap/tools/make_grid.py from maps/sessions (kinds: see its header)"
               % datetime.now().strftime("%Y-%m-%d %H:%M"))
    out.append("\t".join(map(str, ["grid", round(plot_w), round(plot_d), round(cell_w), round(cell_d), weeks,
                                   first.isoformat(), len(sessions), nb, LETTER])))
    day = first
    while day <= last + timedelta(days=6 - last.weekday()):
        col, row, x0, z0 = cell_corner(day)
        n = len(by_day.get(day, []))
        out.append("\t".join(map(str, ["day", day.isoformat(), col, row, round(x0), round(z0), round(x0 + cell_w),
                                       round(z0 + cell_d), n, day.strftime("%a %d %b").upper()])))
        day += timedelta(days=1)
    for s in sessions:
        repos = len(s["blocks"])
        tallest = max([int(r["height"] or 0) for r in s["rows"]] + [0])
        commits = sum(int(r["commits"] or 0) for r in s["rows"])
        out.append("\t".join(map(str, ["plot", s["id"], s["start"].date().isoformat(), s["slot"], round(s["x0"]),
                                       round(s["z0"]), round(s["x0"] + plot_w), round(s["z0"] + plot_d),
                                       round(s["cx"]), round(s["cz"]), commits, len(s["rows"]), repos, tallest,
                                       s["start"].strftime("%Y-%m-%d %H:%M"), s["end"]])))
        for repo, b in sorted(s["blocks"].items()):
            out.append("\t".join(map(str, ["block", s["id"], repo, b["system"], round(s["cx"] + b["lx"]),
                                           round(s["cz"] + b["lz"]), b["buildings"]])))
        for r in s["rows"]:
            out.append("\t".join(["building", s["id"], str(round(s["cx"] + r["x"])), str(round(s["cz"] + r["z"])),
                                  str(r["side"])]
                                 + [r.get(c, "") for c in cols]))
    return "\n".join(out) + "\n", sessions, (plot_w, plot_d, cell_w, cell_d, weeks, total_w, total_d)


def main():
    ap = argparse.ArgumentParser(description="every session's city on one calendar grid")
    ap.add_argument("--out", help="file to write (default maps/grid.vgrid); - = stdout")
    a = ap.parse_args()
    text, sessions, dims = build()
    if a.out == "-":
        sys.stdout.write(text)
        return
    path = a.out or os.path.join(HERE, "maps", "grid.vgrid")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    plot_w, plot_d, cell_w, cell_d, weeks, total_w, total_d = dims
    print("wrote", path)
    print("%d sessions, %d buildings; %d weeks; plot %dx%d, day cell %dx%d, whole grid %dx%d"
          % (len(sessions), sum(len(s["rows"]) for s in sessions), weeks, plot_w, plot_d,
             cell_w, cell_d, total_w, total_d))


if __name__ == "__main__":
    main()
