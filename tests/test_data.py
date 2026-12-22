"""Check that the data supports what the dashboard and the README say."""
import csv
import json
import math
import re
import zipfile
from collections import Counter
from pathlib import Path

import pytest
from shapely.geometry import shape
from shapely.ops import linemerge, unary_union

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with open(ROOT / "data" / f"{name}.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def layer(name):
    doc = json.loads((ROOT / "data" / f"{name}.geojson").read_text(encoding="utf-8"))
    return [(f["properties"], shape(f["geometry"])) for f in doc["features"]]


def test_one_winner_per_race():
    years = [int(r["year"]) for r in table("winners")]
    assert len(years) == len(set(years)) == 42
    assert set(range(1973, 2026)) - set(years) == {1978, 2020, *range(1981, 1990)}


def test_team_wins():
    wins = Counter(r["team"] for r in table("winners"))
    assert wins == {"McLaren": 9, "Ferrari": 9, "Red Bull": 7, "Mercedes": 6, "Williams": 4, "Benetton": 2,
                    "Jordan": 1, "Renault": 1, "Ligier": 1, "Brabham": 1, "Lotus": 1}


def test_only_four_drivers_have_three_wins_or_more():
    wins = Counter(r["driver"] for r in table("winners"))
    assert {d: n for d, n in wins.items() if n >= 3} == {"Schumacher": 4, "Verstappen": 3, "Hamilton": 3, "Vettel": 3}


def test_turns_per_circuit():
    turns = {r["circuit"]: int(r["turns"]) for r in table("turns")}
    assert len(turns) == 24 and turns["interlagos"] == 15
    assert sum(n > 15 for n in turns.values()) == 15
    assert (max(turns.values()), min(turns.values())) == (27, 10)


def test_sectors_join_into_a_closed_track():
    sectors = layer("sectors")
    assert [p["sector"] for p, _ in sectors] == [1, 2, 3]
    ends = [p for _, g in sectors for p in (g.coords[0], g.coords[-1])]
    for x, y in ends:  # each end meets the start of another sector, within a few metres
        assert sum(abs(x - a) < 5e-5 and abs(y - b) < 5e-5 for a, b in ends) == 2


def test_track_length_is_close_to_the_official_4309_metres():
    metres = 0
    for _, line in layer("sectors"):
        for (x1, y1), (x2, y2) in zip(line.coords, line.coords[1:]):
            metres += math.hypot((x2 - x1) * 111_320 * math.cos(math.radians(y1)), (y2 - y1) * 110_750)
    assert abs(metres - 4309) < 60, metres


def test_the_15_turns_are_on_the_track():
    track = unary_union([g for _, g in layer("sectors")])
    turns = layer("turns")
    assert [p["turn"] for p, _ in turns] == list(range(1, 16))
    assert max(track.distance(g) for _, g in turns) < 1e-4


@pytest.mark.parametrize("name", ["areas", "streets", "sectors", "turns", "countries"])
def test_geometries_are_valid(name):
    assert all(g.is_valid and not g.is_empty for _, g in layer(name))


def test_nothing_private_is_published():
    pattern = re.compile(r"password=|[A-Z]:[\\/](?:Users|DOCUMENTS|escritorio)|@gmail", re.I)
    files = [p for p in ROOT.rglob("*") if p.suffix in {".py", ".md", ".sql", ".csv", ".geojson", ".txt"}
             and ".git" not in p.parts and ".tmp" not in p.parts and p != Path(__file__).resolve()]
    assert [p.name for p in files if pattern.search(p.read_text(encoding="utf-8"))] == []


def test_qgis_project_has_no_user_details():
    with zipfile.ZipFile(ROOT / "qgis" / "interlagos.qgz") as project:
        text = "".join(project.read(n).decode("utf-8") for n in project.namelist() if n.endswith(".qgs"))
    assert "../data/areas.geojson" in text
    assert not re.search(r"password=|saveUser=|[A-Z]:/", text)


def test_local_links_exist():
    for page in [ROOT / "README.md", *(ROOT / "tutorial").glob("*.md")]:
        for link in re.findall(r"\]\(([^)#]+)\)", page.read_text(encoding="utf-8")):
            assert link.startswith("http") or (page.parent / link).exists(), f"{page.name}: {link}"
