"""grid_svg.py - maps/grid.vgrid seen from straight above, as an SVG picture (a check of the layout, no engine).

    python3 -I tools/grid_svg.py [GRID] [OUT.svg]      default maps/grid.vgrid -> maps/grid_top.svg
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "maps", "grid.vgrid")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "maps", "grid_top.svg")
COLOUR = {"gold": "#FFC832", "green": "#4CFF6A", "hotpink": "#FF4FD8", "red": "#FF3838", "white": "#F0F0FF"}
ROAD = {"ENGINES": "#38D8FF", "GAMES": "#FF9A3C", "BLOCKS": "#B48CFF", "TOOLS": "#FFE04A", "SYSTEM": "#9AA8C0"}

rows = [l.split("\t") for l in open(SRC, encoding="utf-8").read().splitlines() if l and not l.startswith("#")]
days = [r for r in rows if r[0] == "day"]
x0 = min(float(r[4]) for r in days); x1 = max(float(r[6]) for r in days)
z0 = min(float(r[5]) for r in days); z1 = max(float(r[7]) for r in days)
pad = 3000
W = 1600
k = W / (x1 - x0 + 2 * pad)
H = int((z1 - z0 + 2 * pad) * k)


def px(x):
    return (x - x0 + pad) * k


def pz(z):
    return (z1 + pad - z) * k   # the largest z (first week) at the top


svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" style="background:#05070C">' % (W, H)]
for r in days:
    a, b, c, d = map(float, r[4:8])
    col = "#3A5A8A" if r[8] != "0" else "#1A2438"
    svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1"/>'
               % (px(a), pz(d), (c - a) * k, (d - b) * k, col))
    svg.append('<text x="%.1f" y="%.1f" fill="%s" font-family="monospace" font-size="10">%s</text>'
               % (px(a) + 3, pz(d) + 11, col, r[9]))
for r in rows:
    if r[0] == "road":
        pts = " ".join("%.1f,%.1f" % (px(float(p.split(",")[0])), pz(float(p.split(",")[1]))) for p in r[6].split())
        svg.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="0.8" opacity="0.75"/>'
                   % (pts, ROAD.get(r[2], "#FFFFFF")))
for r in rows:
    if r[0] == "block":
        lots = int(r[6]); bx, bz = float(r[4]), float(r[5])
        deep = (lots + 2) // 3
        svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#3A5A8A" stroke-width="0.5"/>'
                   % (px(bx), pz(bz + deep * 400), 1200 * k, deep * 400 * k))
    elif r[0] == "building":
        x, z, colour = float(r[2]), float(r[3]), r[11]
        svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
                   % (px(x - 120), pz(z + 120), 240 * k, 240 * k, COLOUR.get(colour, "#FFFFFF")))
    elif r[0] == "plot":
        svg.append('<text x="%.1f" y="%.1f" fill="#8FB0E0" font-family="monospace" font-size="8">%s</text>'
                   % (px(float(r[4])) + 2, pz(float(r[5])) - 2, r[14][11:]))
svg.append("</svg>")
open(OUT, "w", encoding="utf-8").write("\n".join(svg) + "\n")
print("wrote", OUT)
