"""make_grid.py - every working session's city on one calendar grid, with roads between them (VectorMap step 2).

    python3 -I tools/make_grid.py              writes maps/grid.vgrid from maps/sessions/*.vmap, prints a summary
    python3 -I tools/make_grid.py --out -      the table on stdout

The owner's answers of 11 Dec: a neighbourhood is a WORKING SESSION; show them on a CALENDAR; ROADS first.

The calendar: a column a weekday (Monday first), a row a week (the first week at the top). Every day is a cell of
3 x 2 plots, one plot a session of that day in time order (a session belongs to the day it started; 13 Nov has the
most: 5). Every plot is as big as the biggest city, so a small session stands in the middle of an open plot.
A day with no session is an empty cell. A new session only fills the next plot: nothing placed ever moves
(the anchor day, the plot size and the lanes are fixed; a lane goes to a repo when it first appears).

A city inside its plot is laid out as the VectorMap card lays out a day (LIB_DEV/VectorMap, VMap.Layout): one
block a repo, blocks in system order then by name, kLotsAcross lots across, one building a lot.

A road joins a repo's block in one session to the same repo's block in the next session it was worked in. It
runs on the streets: out of the block to the street below its plot, along it to the avenue right of the plot, up
or down the avenue to the street below the other plot, along that to the other block. Every repo has its own lane,
so a repo's road can be followed through the weeks.

Coordinates as the card uses them: x to the right, z up the map (the first week has the largest z), y down is up
(the card draws at y = 0 and storeys at -y). Lines of the table (tab-separated, first item = kind):
  grid      plotW  plotD  cellW  cellD  weeks  first-monday  sessions  buildings  roads
  day       date  col  row  x0  z0  x1  z1  sessions  label           (a calendar cell; x0,z0 its low corner)
  plot      id  date  slot  x0  z0  x1  z1  cx  cz  commits  buildings  repos  tallest  start  end
  block     id  repo  system  x0  z0  lots
  building  id  x  z  then the session table's columns (system concept feature kind footprint height glow colour
            beacons label commits lines last note)
  road      repo  system  lane  from-id  to-id  points  (points = "x,z x,z ..." on the ground)
"""
import argparse
import math
import os
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SESSIONS = os.path.join(HERE, "maps", "sessions")

# the card's numbers (LIB_DEV/VectorMap/Vibecode3D_Play_VectorMap.livecodescript)
LOT = 400
STREET = 320
LOTS_ACROSS = 3
SYSTEMS = ["ENGINES", "GAMES", "BLOCKS", "TOOLS", "SYSTEM"]
# the grid's own
PLOTS_ACROSS, PLOTS_DEEP = 3, 2
# fixed for good, so a new session never moves what is placed (a bigger city overflows its plot, it is not resized)
ANCHOR = "2026-11-09"  # the Monday of the first session's week: the calendar's top left cell stands at x 0, z 0
PLOT_W = PLOT_D = 10800  # the biggest city so far: 10320 x 10560 (20 Nov 04:13, 46 repos)
PLOT_GAP = 3600      # street between two plots of a day
AVENUE = 6000        # street between two days (and two weeks)
LANE = 50            # a repo's lane in a street: lanes in the order repos first appear, LANES of them, then again
LANES = 60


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


def city_layout(rows):
    """as VMap.Layout: blocks (repo, system, x0, z0, lots) and each row's x, z, around the city's middle"""
    per, order = {}, []
    for r in rows:
        if r["concept"] not in per:
            sysn = SYSTEMS.index(r["system"]) + 1 if r["system"] in SYSTEMS else 9
            order.append((sysn, r["concept"]))
            per[r["concept"]] = 0
        per[r["concept"]] += 1
        r["lot"] = per[r["concept"]]
    order.sort(key=lambda t: t[1])
    order.sort(key=lambda t: t[0])
    n = len(order)
    cols = max(1, lc_round(math.sqrt(n) + 0.49))
    nrows = (n + cols - 1) // cols
    max_rows = max([1] + [(per[repo] + LOTS_ACROSS - 1) // LOTS_ACROSS for _, repo in order])
    bw, bd = LOTS_ACROSS * LOT, max_rows * LOT
    w = cols * bw + (cols - 1) * STREET
    d = nrows * bd + (nrows - 1) * STREET
    blocks = {}
    for i, (_, repo) in enumerate(order):
        c, rr = i % cols, i // cols
        blocks[repo] = {"x0": c * (bw + STREET) - w / 2, "z0": (nrows - 1 - rr) * (bd + STREET) - d / 2,
                        "lots": per[repo], "system": ""}
    for r in rows:
        b = blocks[r["concept"]]
        b["system"] = r["system"]
        k = r["lot"] - 1
        r["x"] = b["x0"] + (k % LOTS_ACROSS) * LOT + LOT / 2
        r["z"] = b["z0"] + (k // LOTS_ACROSS) * LOT + LOT / 2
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
    # roads: a repo from one session to the next it was worked in
    seen, order = {}, []
    for s in sessions:
        for repo, b in s["blocks"].items():
            if repo not in seen:
                seen[repo] = []
                order.append(repo)
            seen[repo].append((s, b))
    lane_of = {r: i for i, r in enumerate(order)}       # first appearance
    with_roads = [r for r in order if len(seen[r]) > 1]
    roads = []
    for repo in with_roads:
        lane = lane_of[repo]
        off = ((lane % LANES) - (LANES - 1) / 2) * LANE   # across the street, from its middle
        for (a, ba), (b, bb) in zip(seen[repo], seen[repo][1:]):
            ax = a["cx"] + ba["x0"] + LOTS_ACROSS * LOT / 2
            bx = b["cx"] + bb["x0"] + LOTS_ACROSS * LOT / 2
            az, bz = a["cz"] + ba["z0"], b["cz"] + bb["z0"]
            za = a["street"] + off
            zb = b["street"] + off
            if a["prow"] == b["prow"]:
                pts = [(ax, az), (ax, za), (bx, za), (bx, bz)]
            else:
                av = a["avenue"] + off
                pts = [(ax, az), (ax, za), (av, za), (av, zb), (bx, zb), (bx, bz)]
            roads.append((repo, ba["system"] or bb["system"], lane, a["id"], b["id"], pts))

    nb = sum(len(s["rows"]) for s in sessions)
    out.append("# VectorMap grid, made %s by LIB_VectorMap/tools/make_grid.py from maps/sessions (kinds: see its header)"
               % datetime.now().strftime("%Y-%m-%d %H:%M"))
    out.append("\t".join(map(str, ["grid", round(plot_w), round(plot_d), round(cell_w), round(cell_d), weeks,
                                   first.isoformat(), len(sessions), nb, len(roads)])))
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
            out.append("\t".join(map(str, ["block", s["id"], repo, b["system"], round(s["cx"] + b["x0"]),
                                           round(s["cz"] + b["z0"]), b["lots"]])))
        for r in s["rows"]:
            out.append("\t".join(["building", s["id"], str(round(s["cx"] + r["x"])), str(round(s["cz"] + r["z"]))]
                                 + [r.get(c, "") for c in cols]))
    for repo, system, lane, a, b, pts in roads:
        out.append("\t".join(map(str, ["road", repo, system, lane, a, b,
                                       " ".join("%d,%d" % (round(x), round(z)) for x, z in pts)])))
    return "\n".join(out) + "\n", sessions, roads, (plot_w, plot_d, cell_w, cell_d, weeks, total_w, total_d)


def main():
    ap = argparse.ArgumentParser(description="every session's city on one calendar grid, with roads")
    ap.add_argument("--out", help="file to write (default maps/grid.vgrid); - = stdout")
    a = ap.parse_args()
    text, sessions, roads, dims = build()
    if a.out == "-":
        sys.stdout.write(text)
        return
    path = a.out or os.path.join(HERE, "maps", "grid.vgrid")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    plot_w, plot_d, cell_w, cell_d, weeks, total_w, total_d = dims
    print("wrote", path)
    print("%d sessions, %d buildings, %d roads; %d weeks; plot %dx%d, day cell %dx%d, whole grid %dx%d"
          % (len(sessions), sum(len(s["rows"]) for s in sessions), len(roads), weeks, plot_w, plot_d,
             cell_w, cell_d, total_w, total_d))
    longest = {}
    for r in roads:
        longest[r[0]] = longest.get(r[0], 0) + 1
    print("Longest roads (sessions joined):", ", ".join("%s %d" % (k, v + 1) for k, v in
                                                       sorted(longest.items(), key=lambda t: -t[1])[:8]))


if __name__ == "__main__":
    main()
