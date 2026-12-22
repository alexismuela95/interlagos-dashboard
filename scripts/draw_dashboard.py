"""Draw the Interlagos dashboard from the files in data/.

The layout, fonts and colour ramps are those of Alexis Muela's Tableau dashboard.
Every position is in pixels of the original canvas: 1750 x 750, origin at the top left.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MPath
from shapely import get_coordinates
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "images"
W, H = 1750, 750

GREEN, YELLOW, BLUE, INK = "#00BA44", "#FEDD00", "#1BA3C6", "#1B1B1B"
WHITE, SOFT, PALE = "#FFFFFF", "#B4B4B4", "#D4D4D4"
SECTOR = {1: BLUE, 2: YELLOW, 3: "#0E9F3F"}
RAMP_YEARS = LinearSegmentedColormap.from_list("years", ["#009739", "#1a9f4c", "#38a862", "#58b079", "#7bb992", "#a1c1ad", "#cacaca",
                                                         "#d2ceaf", "#dbd192", "#e4d572", "#ecd84e", "#f5da28", "#fedd00"])
RAMP_TEAMS = LinearSegmentedColormap.from_list("teams", ["#cfcfcf", "#ddd49a", "#ebd85e", "#fedd00"])
RAMP_DRIVERS = LinearSegmentedColormap.from_list("drivers", ["#cfcfcf", "#9cc3ad", "#6fb78d", "#34a563", "#039440"])
RAMP_TURNS = LinearSegmentedColormap.from_list("turns", ["#cfcfcf", "#a2cab1", "#77c694", "#4dc278", "#26be5d", "#00ba44"])

TABLE_ROWS = (6, 6, 5, 5, 6, 5, 5, 4)  # winners per line in the original
TURN_LABEL = {1: (-4, 20), 2: (0, -16), 3: (-1, 15), 4: (13, -9), 5: (-2, -14), 6: (2, 17), 7: (7, -9), 8: (2, 15), 9: (6, 15), 10: (17, -8),
              11: (0, -14), 12: (13, 0), 13: (3, -14), 14: (-9, -19), 15: (-17, 1)}
CIRCUIT_NAME = {"spa-francorchamps": "Spa", "las-vegas": "Las-vegas"}

for font in ("GOTHIC.TTF", "GOTHICB.TTF"):  # Century Gothic when available
    if (Path("C:/Windows/Fonts") / font).exists():
        font_manager.fontManager.addfont(str(Path("C:/Windows/Fonts") / font))
plt.rcParams["font.family"] = ["Century Gothic", "Arial", "DejaVu Sans"]


def rows(name):
    with open(DATA / f"{name}.csv", encoding="utf-8") as file:
        return [{k: int(v) if v.isdigit() else v for k, v in row.items()} for row in csv.DictReader(file)]


def layer(name):
    doc = json.loads((DATA / f"{name}.geojson").read_text(encoding="utf-8"))
    return [(f["properties"], shape(f["geometry"])) for f in doc["features"]]


def mercator(xy):
    xy = np.asarray(xy, dtype=float)[:, :2]
    return np.column_stack([np.radians(xy[:, 0]), -np.log(np.tan(np.pi / 4 + np.radians(xy[:, 1]) / 2))])


def fit(lon_lat, pixels):
    """Scale and shift that place map coordinates on the canvas (least squares)."""
    m, p = mercator(lon_lat), np.asarray(pixels, dtype=float)
    mc, pc = m.mean(0), p.mean(0)
    scale = ((m - mc) * (p - pc)).sum() / ((m - mc) ** 2).sum()
    return lambda xy: (mercator(xy) - mc) * scale + pc


# Four turns measured on the original image
TO_CANVAS = fit([(-46.698868, -23.706399), (-46.694083, -23.699663), (-46.697312, -23.696970), (-46.700555, -23.701014)],
                [(366.9, 647.4), (592.9, 299.6), (440.4, 159.4), (287.9, 369.2)])
TO_INSET = fit([(-73.98, -7.1), (-34.8, -7.1), (-53.4, -33.75), (-60.2, 5.27)], [(64, 596), (235, 596), (155, 733), (125, 548)])


class Canvas:
    def __init__(self):
        self.fig = plt.figure(figsize=(W / 100, H / 100), facecolor="black")
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set(xlim=(0, W), ylim=(H, 0))
        self.ax.axis("off")

    def text(self, x, y, value, size, color=WHITE, ha="center", bold=False, z=20, **kw):
        """Size is the point size used in Tableau."""
        return self.ax.text(x, y, value, fontsize=size * 0.96, color=color, ha=ha, va=kw.pop("va", "center_baseline"),
                            weight="bold" if bold else "normal", zorder=z, **kw)

    def right_edge(self, artist):
        return self.ax.transData.inverted().transform(artist.get_window_extent(self.fig.canvas.get_renderer()))[1][0]

    def top_edge(self, artist):
        return self.ax.transData.inverted().transform(artist.get_window_extent(self.fig.canvas.get_renderer()))[1][1]

    def width(self, value, size, bold=False):
        artist = self.text(0, 0, value, size, ha="left", bold=bold)
        edge = self.right_edge(artist)
        artist.remove()
        return edge

    def box(self, x, y, w, h, color, alpha=1.0, z=10, **kw):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=color, alpha=alpha, zorder=z, lw=kw.pop("lw", 0), **kw))

    def polygons(self, geoms, project, clip, **style):
        verts, codes = [], []
        for geom in geoms:
            for poly in getattr(geom, "geoms", [geom]):
                for ring in (poly.exterior, *poly.interiors):
                    xy = project(ring.coords)
                    verts.append(xy)
                    codes += [MPath.MOVETO] + [MPath.LINETO] * (len(xy) - 2) + [MPath.CLOSEPOLY]
        patch = PathPatch(MPath(np.concatenate(verts), codes), **style)
        self.ax.add_patch(patch)
        patch.set_clip_path(Rectangle(clip[:2], *clip[2:], transform=self.ax.transData))

    def lines(self, geoms, project, clip, **style):
        parts = [project(get_coordinates(p)) for g in geoms for p in getattr(g, "geoms", [g])]
        collection = LineCollection(parts, capstyle="round", joinstyle="round", **style)
        self.ax.add_collection(collection)
        collection.set_clip_path(Rectangle(clip[:2], *clip[2:], transform=self.ax.transData))


def background(c):
    frame = (9, 9, 1732, 732)
    c.box(*frame, "#333333", z=0)
    areas = [g for p, g in layer("areas") if p.get("leisure") != "sports_centre" and p.get("landuse") != "residential"]
    areas.sort(key=lambda g: -g.area)
    c.polygons(areas[:60], TO_CANVAS, frame, fc="#4E4E4E", ec="black", lw=0.5, zorder=1)
    c.polygons(areas[60:], TO_CANVAS, frame, fc="#4E4E4E", ec="black", lw=0.4, zorder=2)
    c.lines([g for _, g in layer("streets")], TO_CANVAS, frame, colors=INK, linewidths=1.5, alpha=0.75, zorder=3)
    for x, y, w, h, alpha in ((1053, 168, 679, 536, .49), (18, 15, 1144, 105, .51), (13, 121, 252, 418, .65), (1172, 14, 282, 105, .51),
                              (647, 128, 395, 575, .56), (1463, 14, 270, 105, .51), (1315, 464, 406, 214, .33), (1051, 127, 681, 33, .51),
                              (1316, 415, 407, 45, .24), (615, 128, 29, 575, .51), (1318, 707, 143, 28, .61), (1465, 707, 267, 28, .61)):
        c.box(x, y, w, h, INK, alpha, z=4)


def track(c):
    frame = (9, 9, 1732, 732)
    ends = {}
    for props, geom in layer("sectors"):
        c.lines([geom], TO_CANVAS, frame, colors=SECTOR[props["sector"]], linewidths=2.1, alpha=0.9, zorder=11)
        ends[props["sector"]] = TO_CANVAS(geom.coords)
    for props, point in layer("turns"):
        n = props["turn"]
        x, y = TO_CANVAS(point.coords)[0]
        c.ax.scatter([x], [y], s=36, c=SECTOR[1 if n <= 3 else 2 if n <= 11 else 3], edgecolors=INK, linewidths=0.8, zorder=12)
        c.text(x + TURN_LABEL[n][0], y + TURN_LABEL[n][1], str(n), 13, z=13)
    # start line flag and direction of travel
    angle = math.radians(-17)
    turn = np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]])
    place = lambda pts, at: np.asarray(pts) @ turn.T + at
    for i in range(3):
        for j in range(5):
            square = [(i * 5 - 7.5, j * 5 - 12.5), (i * 5 - 2.5, j * 5 - 12.5), (i * 5 - 2.5, j * 5 - 7.5), (i * 5 - 7.5, j * 5 - 7.5)]
            c.ax.add_patch(Polygon(place(square, (298, 502)), fc=WHITE if (i + j) % 2 == 0 else "black", lw=0, zorder=12))
    c.ax.add_patch(Polygon(place([(-7.5, -11), (7.5, -11), (7.5, 11), (-7.5, 11)], (309, 526)), fc=WHITE, lw=0, zorder=12))
    for dy in (-6, 0, 6):
        arrow = place([(-4.5, dy - 2), (0, dy + 2), (4.5, dy - 2)], (309, 526))
        c.ax.plot(arrow[:, 0], arrow[:, 1], color="black", lw=1.2, zorder=13)


def header(c):
    x, y = 19, 95
    for value, size, color, bold, gap in (("INTER", 48, GREEN, True, 0), ("LAGOS", 48, YELLOW, True, 15), ("Grand Prix ·", 27.5, WHITE, True, 8), ("José Carlos Pace Circuit", 27.5, WHITE, False, 0)):
        x = c.right_edge(c.text(x, y, value, size, color, ha="left", bold=bold, va="baseline")) + gap
    for cx, first, second, third, fourth in ((1312, "LOCATION", None, "LENGTH", "4.309 km"), (1597, "LAPS", "71", "ELEVATION", "765 m.a.s.l.")):
        c.text(cx, 31, first, 13, bold=True)
        if second:
            c.text(cx, 54, second, 13)
        c.text(cx, 79, third, 13, bold=True)
        c.text(cx, 102, fourth, 13)
    edge = c.right_edge(c.text(1264, 54, "SÃO", 13, "#009739", ha="left", bold=True))
    c.text(edge + 4, 54, "PAULO", 13, YELLOW, ha="left", bold=True)


def turns_chart(c):
    data = rows("turns")
    start, unit = 0, 3.86  # bars start at zero
    x0 = 120.5
    for tick in (10, 20, 30):
        x = x0 + (tick - start) * unit
        c.ax.plot([x, x], [124, 511], color="#8C8C8C", lw=0.7, ls=(0, (4, 3)), zorder=11, alpha=0.7)
        c.text(x, 525, str(tick), 11, GREEN)
    for i, row in enumerate(data):
        y = 133.5 + i * 15.9
        name = CIRCUIT_NAME.get(row["circuit"], row["circuit"].capitalize())
        c.box(x0, y - 5.9, (row["turns"] - start) * unit, 11.8, RAMP_TURNS((row["turns"] - 10) / 17), z=12)
        c.text(x0 - 4, y, name, 10.5, GREEN, ha="right")
        if name == "Interlagos":
            c.box(37, y - 8.5, 166, 17, "none", z=13, ec=GREEN, lw=0.9)
            c.text(182, y, "15", 11, GREEN, ha="left")
    c.text(232, 134, "27", 11, PALE, ha="left")
    c.text(163, 499, "10", 11, PALE, ha="left")
    label = c.text(218, 509, "Number of", 14, SOFT, ha="center", rotation=90, va="bottom")
    c.text(218, c.top_edge(label) - 5, "Turns", 14, WHITE, rotation=90, va="bottom")


def inset(c):
    clip = (13, 544, 253, 192)
    c.box(*clip, "#2E2E2E", z=10)
    countries = layer("countries")
    c.polygons([g for p, g in countries if p["name"] != "Brazil"], TO_INSET, clip, fc="#404040", ec="#5A5A5A", lw=0.6, zorder=11)
    c.polygons([g for p, g in countries if p["name"] == "Brazil"], TO_INSET, clip, fc=GREEN, ec="black", lw=0.7, alpha=0.78, zorder=12)
    x, y = TO_INSET([(-46.6972, -23.7011)])[0]
    c.ax.scatter([x], [y], s=26, c=GREEN, edgecolors="black", linewidths=0.9, zorder=13)
    c.text(165, 604, "Brazil", 9, WHITE)


def winners_table(c):
    data, first = rows("winners"), 0
    label = c.text(633, 703, "WINNERS", 14, YELLOW, bold=True, rotation=90, va="bottom")
    c.text(633, c.top_edge(label) - 7, "HISTORIC", 11, GREEN, rotation=90, va="bottom")
    for line, count in enumerate(TABLE_ROWS):
        x, y = 655, 147 + line * 68.2
        for row in data[first:first + count]:
            width = max(c.width(str(row["year"]), 14, True), c.width(row["driver"], 10.3), c.width(row["team"], 10.3))
            color = RAMP_YEARS((row["year"] - 1973) / 52)
            c.text(x + width / 2, y, str(row["year"]), 14, color, bold=True)
            c.text(x + width / 2, y + 24, row["driver"], 10.3, color)
            c.text(x + width / 2, y + 44.5, row["team"], 10.3, color)
            x += width + 5.5
        first += count


def wins(c, groups, detail, x0, y0, step, cell, height, ramp, first_year, last_year, label_color, label_size, small):
    for i, (name, races) in enumerate(groups):
        y = y0 + i * step
        c.text(x0 - 5, y, name, label_size, label_color, ha="right")
        for j, race in enumerate(races):
            c.box(x0 + j * cell, y - height / 2, cell, height, ramp((race["year"] - first_year) / (last_year - first_year)), z=12,
                  lw=0)
            c.ax.plot([x0 + (j + 1) * cell] * 2, [y - height / 2, y + height / 2], color="black", lw=0.4, alpha=0.25, zorder=13)
            c.text(x0 + (j + 0.5) * cell, y - 8, str(race["year"]), 11, "#2B2B2B")
            c.text(x0 + (j + 0.5) * cell, y + 8.5, race[detail], small, "#2B2B2B")
        yield x0 + len(races) * cell, y, len(races)


def group_wins(key):
    groups = defaultdict(list)
    for race in rows("winners"):
        groups[race[key]].insert(0, race)
    return sorted(groups.items(), key=lambda g: (-len(g[1]), -g[1][0]["year"]))


def victories(c):
    edge = c.right_edge(c.text(1055, 144, "TEAM VICTORIES", 14.5, WHITE, ha="left"))
    c.text(edge + 6, 144, "Historic", 14.5, SOFT, ha="left")
    for x, y, total in wins(c, group_wins("team"), "driver", 1133, 191, 49.55, 64.4, 39, RAMP_TEAMS, 1973, 2025, YELLOW, 11.8, 7.3):
        c.text(x + 4, y, str(total), 11, PALE, ha="left")
    c.text(1317, 431, "Driver Victories", 14.5, WHITE, ha="left")
    c.text(1317, 456, "Top 4", 11, PALE, ha="left")
    top = group_wins("driver")[:4]
    list(wins(c, top, "team", 1435, 496, 53.8, 57.6, 40, RAMP_DRIVERS, 1994, 2024, GREEN, 11.8, 7.8))


def main():
    c = Canvas()
    for part in (background, track, header, turns_chart, inset, winners_table, victories):
        part(c)
    c.text(1321, 726, "Design Alexis Muela", 9, WHITE, ha="left")
    c.text(1469, 726, "Data github(f1DB/f1-circuits), © OpenStreetMap", 8.2, WHITE, ha="left")
    OUT.mkdir(exist_ok=True)
    c.fig.savefig(OUT / "interlagos-dashboard.png", dpi=200, facecolor="black")
    print("saved")


if __name__ == "__main__":
    main()
