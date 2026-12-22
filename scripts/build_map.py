"""Clean the raw GIS layers used by the dashboard background.

Usage: python scripts/build_map.py --raw FOLDER_WITH_QGIS_EXPORTS --world WORLD_GEOJSON
"""
import argparse
import json
from pathlib import Path

from shapely import make_valid, set_precision
from shapely.geometry import box, mapping, shape
from shapely.ops import unary_union
from shapely.prepared import prep

DATA = Path(__file__).resolve().parents[1] / "data"
FRAME = box(-46.7072, -23.7100, -46.6690, -23.6930)  # what the dashboard shows
TOLERANCE = 0.000005  # degrees, about half a metre


def read(path):
    for feature in json.loads(path.read_text(encoding="utf-8"))["features"]:
        if feature["geometry"]:
            geom = shape(feature["geometry"])
            yield feature["properties"], geom if geom.is_valid else make_valid(geom)


def write(name, rows):
    features = []
    for props, geom in rows:
        geom = set_precision(geom, 1e-6)
        if not geom.is_empty:
            features.append({"type": "Feature", "properties": props, "geometry": mapping(geom)})
    text = json.dumps({"type": "FeatureCollection", "name": name, "features": features},
                      ensure_ascii=False, separators=(",", ":"))
    (DATA / f"{name}.geojson").write_text(text, encoding="utf-8")
    print(f"{name:10} {len(features):6} features {len(text) / 1e6:5.2f} MB")


def clip(rows, kind, keep):
    ready = prep(FRAME)
    for props, geom in rows:
        if not ready.intersects(geom):
            continue
        piece = geom.intersection(FRAME).simplify(TOLERANCE)
        parts = [g for g in getattr(piece, "geoms", [piece]) if kind in g.geom_type and not g.is_empty]
        if parts:
            source = props.get("osm_id") or f"way/{props.get('osm_way_id')}"
            yield {"osm_id": source} | {k: props[k] for k in keep if props.get(k)}, unary_union(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--world", type=Path, required=True)
    args = parser.parse_args()
    raw = args.raw
    sectors = sorted(read(raw / "circuito_br.geojson"), key=lambda r: r[0]["SECTOR"])
    write("sectors", [({"sector": int(p["SECTOR"][-1])}, g) for p, g in sectors])
    write("turns", [({"turn": p["id"]}, g) for p, g in read(raw / "curvas_br_points.geojson")])
    write("areas", clip(read(raw / "polig_bra.geojson"), "Polygon", ["name", "building", "leisure", "landuse", "natural"]))
    write("streets", clip(read(raw / "string_bra.geojson"), "Line", ["name", "highway"]))
    view = box(-85, -36, -30, 8)
    countries = []
    for props, geom in read(args.world):
        if geom.intersects(view):
            countries.append(({"name": props.get("name") or props.get("NAME") or props.get("ADMIN")}, geom.intersection(view)))
    write("countries", countries)


if __name__ == "__main__":
    main()
