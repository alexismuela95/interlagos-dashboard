"""Draw the figures of the tutorial.

Run scripts/draw_dashboard.py and qgis/build_project.py first: this script reuses their images.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from draw_dashboard import GREEN, INK, SOFT, WHITE, YELLOW

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "tutorial"
DARK = "#262626"


def canvas(width, height):
    fig = plt.figure(figsize=(width / 100, height / 100), facecolor=DARK)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, width), ylim=(height, 0))
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(name)


def tables():
    """The five F1DB tables and the keys that join them."""
    fig, ax = canvas(1100, 520)
    boxes = {
        "circuit": (50, 60, ["id", "turns"]),
        "race": (50, 280, ["id", "year", "circuit_id"]),
        "race_data": (430, 200, ["race_id", "type", "position_number", "driver_id", "constructor_id"]),
        "driver": (820, 60, ["id", "last_name"]),
        "constructor": (820, 320, ["id", "name"]),
    }
    spot = {}
    for name, (x, y, fields) in boxes.items():
        height = 52 + 32 * len(fields)
        ax.add_patch(FancyBboxPatch((x, y), 230, height, boxstyle="round,pad=0,rounding_size=6", fc="#333333", ec="#5a5a5a", lw=1))
        ax.text(x + 16, y + 26, name, color=YELLOW, fontsize=14, weight="bold", va="center")
        for i, field in enumerate(fields):
            row = y + 62 + 32 * i
            key = field == "id" or field.endswith("_id")
            ax.text(x + 16, row, field, color=WHITE if key else SOFT, fontsize=11.5, va="center")
            spot[name, field] = (x, x + 230, row)
    joins = [("circuit", "id", "race", "circuit_id"), ("race", "id", "race_data", "race_id"),
             ("driver", "id", "race_data", "driver_id"), ("constructor", "id", "race_data", "constructor_id")]
    for a, fa, b, fb in joins:
        (al, ar, ay), (bl, br, by) = spot[a, fa], spot[b, fb]
        if a == "circuit":
            xs, ys = [ar, ar + 34, ar + 34, br], [ay, ay, by, by]
        elif al < bl:
            middle = (ar + bl) / 2 + 28
            xs, ys = [ar, middle, middle, bl], [ay, ay, by, by]
        else:
            middle = (br + al) / 2
            xs, ys = [al, middle, middle, br], [ay, ay, by, by]
        ax.plot(xs, ys, color=GREEN, lw=1.8, solid_joinstyle="round")
        ax.scatter([xs[0], xs[-1]], [ys[0], ys[-1]], s=26, color=GREEN, zorder=5)
    save(fig, "tables")


def layers():
    """Each QGIS layer alone, in drawing order."""
    names = ["Grounds", "Green areas", "Water", "Buildings", "Minor streets", "Main streets", "Track by sector", "Turns"]
    fig, ax = canvas(1600, 700)
    for i, name in enumerate(names):
        x, y = 24 + (i % 4) * 392, 52 + (i // 4) * 330
        picture = plt.imread(ROOT / ".tmp" / f"layer-{name.lower().replace(' ', '-')}.png")
        ax.imshow(picture, extent=(x, x + 376, y + 265, y), zorder=2, interpolation="lanczos")
        ax.add_patch(Rectangle((x, y), 376, 265, fc="none", ec="#4a4a4a", lw=0.8, zorder=3))
        ax.text(x, y - 18, str(i + 1), color=YELLOW, fontsize=14, weight="bold", va="center")
        ax.text(x + 22, y - 18, name, color=WHITE, fontsize=13, va="center")
    ax.set(xlim=(0, 1600), ylim=(700, 0))
    ax.set_aspect("auto")
    save(fig, "layers")


def sheets():
    """The dashboard with a number on each Tableau sheet."""
    fig, ax = canvas(1750, 750)
    ax.imshow(plt.imread(ROOT / "images" / "interlagos-dashboard.png"), extent=(0, 1750, 750, 0), interpolation="lanczos")
    ax.add_patch(Rectangle((0, 0), 1750, 750, fc="black", alpha=0.45))
    areas = [(16, 122, 248, 418), (16, 546, 248, 190), (270, 122, 368, 610), (646, 128, 392, 560), (1048, 166, 684, 546), (1318, 470, 404, 210)]
    ax.set(xlim=(0, 1750), ylim=(750, 0))
    for i, (x, y, w, h) in enumerate(areas, 1):
        if i == 5:  # the team sheet goes around the driver sheet
            xs = [x, x + w, x + w, 1306, 1306, x, x]
            ys = [y, y, 410, 410, y + h, y + h, y]
            ax.plot(xs, ys, color=YELLOW, lw=2)
        else:
            ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=YELLOW, lw=2))
        cx, cy = x + w / 2, y + h / 2
        if i == 5:
            cx, cy = 1177, 440
        ax.add_patch(Circle((cx, cy), 30, fc=YELLOW, ec="black", lw=1.5, zorder=5))
        ax.text(cx, cy + 1, str(i), fontsize=26, weight="bold", color=INK, ha="center", va="center", zorder=6)
    save(fig, "sheets")


def before_after():
    """The same 24 numbers with default choices and with the choices of the dashboard."""
    with open(ROOT / "data" / "turns.csv", encoding="utf-8") as file:
        data = sorted((r["circuit"], int(r["turns"])) for r in csv.DictReader(file))
    fig = plt.figure(figsize=(14, 6.6), facecolor="white")
    ax = fig.add_axes([0.045, 0.24, 0.42, 0.62])
    colors = plt.cm.tab20.colors
    for i, (name, turns) in enumerate(data):
        ax.bar(i, turns, color=colors[i % 20], edgecolor="black", lw=0.6, label=name)
    ax.set_xticks(range(len(data)), [n for n, _ in data], rotation=90, fontsize=8)
    ax.grid(True, color="#999999", lw=0.7)
    ax.set_ylabel("Sum of turns", fontsize=10)
    ax.legend(ncol=2, fontsize=5.5, loc="upper right", title="circuit", title_fontsize=6)
    ax.set_ylim(0, 40)
    fig.text(0.045, 0.925, "Default choices", fontsize=17, weight="bold", color=INK)
    fig.text(0.545, 0.925, "The dashboard", fontsize=17, weight="bold", color=INK)
    picture = plt.imread(ROOT / "images" / "interlagos-dashboard.png")
    k = picture.shape[1] / 1750
    crop = picture[int(122 * k):int(543 * k), int(16 * k):int(266 * k)]
    right = fig.add_axes([0.545, 0.05, 0.29, 0.84])
    right.imshow(crop, interpolation="lanczos")
    right.set_anchor("NW")
    right.axis("off")
    for i, (head, body) in enumerate([("Sorted", "largest first"), ("One colour", "stronger means more"), ("One box", "Interlagos stands out"),
                                      ("Three numbers", "maximum, minimum\nand Interlagos")]):
        fig.text(0.845, 0.80 - i * 0.17, head, fontsize=13, weight="bold", color="#007a2d")
        fig.text(0.845, 0.765 - i * 0.17, body, fontsize=11, color="#444444", va="top")
    save(fig, "before-after")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tables()
    layers()
    sheets()
    before_after()
