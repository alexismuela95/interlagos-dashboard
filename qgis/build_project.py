"""Build the QGIS project of the tutorial: one map layer per theme, each with its own colour.

Run it with the Python that comes with QGIS:
    python-qgis-ltr qgis/build_project.py
"""
import os
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")  # the labels need a font folder
from qgis.core import (Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
                       QgsFillSymbol, QgsLineSymbol, QgsMapRendererParallelJob, QgsMapSettings, QgsMarkerSymbol, QgsPalLayerSettings,
                       QgsProject, QgsRectangle, QgsReferencedRectangle, QgsRendererCategory, QgsSingleSymbolRenderer, QgsTextFormat,
                       QgsVectorLayer, QgsVectorLayerSimpleLabeling)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor, QFont

ROOT = Path(__file__).resolve().parents[1]
WATER = "\"natural\" IN ('water', 'wetland')"
GREEN = "(\"leisure\" IN ('park', 'pitch') OR \"landuse\" IN ('grass', 'forest') OR \"natural\" IN ('scrub', 'wood'))"
MAIN = "\"highway\" IN ('primary', 'secondary', 'tertiary')"

# name, file, filter, symbol: from bottom to top
LAYERS = [
    ("Grounds", "areas", '"building" IS NULL AND "natural" IS NULL'
                         " AND (\"landuse\" IS NULL OR \"landuse\" NOT IN ('grass', 'forest', 'residential'))"
                         " AND (\"leisure\" IS NULL OR \"leisure\" NOT IN ('park', 'pitch', 'sports_centre'))", ("fill", "#474747")),
    ("Green areas", "areas", f'"building" IS NULL AND {GREEN}', ("fill", "#33683f")),
    ("Water", "areas", WATER, ("fill", "#2a5a75")),
    ("Buildings", "areas", '"building" IS NOT NULL', ("fill", "#7d7d7d")),
    ("Minor streets", "streets", "\"highway\" NOT IN ('raceway', 'primary', 'secondary', 'tertiary')", ("line", "#5c5c5c", 0.2)),
    ("Main streets", "streets", MAIN, ("line", "#a08a5a", 0.4)),
    ("Track by sector", "sectors", "", None),
    ("Turns", "turns", "", None),
]
SECTORS = {1: "#1BA3C6", 2: "#FEDD00", 3: "#0E9F3F"}


def line(color, width):
    return QgsLineSymbol.createSimple({"line_color": color, "line_width": str(width), "capstyle": "round", "joinstyle": "round"})


def style(layer, symbol):
    if layer.name() == "Track by sector":
        layer.setRenderer(QgsCategorizedSymbolRenderer("sector", [QgsRendererCategory(n, line(c, 1.1), f"Sector {n}") for n, c in SECTORS.items()]))
    elif layer.name() == "Turns":
        layer.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(
            {"name": "circle", "color": "#ffffff", "outline_color": "#1b1b1b", "size": "2.2"})))
        text = QgsTextFormat()
        text.setFont(QFont("Century Gothic"))
        text.setSize(10)
        text.setColor(QColor("#ffffff"))
        label = QgsPalLayerSettings()
        label.fieldName, label.placement, label.dist = "turn", Qgis.LabelPlacement.OrderedPositionsAroundPoint, 1.2
        label.setFormat(text)
        layer.setLabeling(QgsVectorLayerSimpleLabeling(label))
        layer.setLabelsEnabled(True)
    elif symbol[0] == "fill":
        layer.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
            {"color": symbol[1], "outline_color": "#1b1b1b", "outline_width": "0.08"})))
    else:
        layer.setRenderer(QgsSingleSymbolRenderer(line(*symbol[1:])))


def drop_user_details(path):
    """QGIS writes the name of the computer user inside the project: remove it."""
    import re
    with zipfile.ZipFile(path) as source:
        files = {n: source.read(n) for n in source.namelist() if n.endswith(".qgs")}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as target:
        for name, body in files.items():
            text = re.sub(r' saveUser(Full)?="[^"]*"', "", body.decode("utf-8"))
            text = re.sub(r"<author>[^<]*</author>", "<author></author>", text)
            target.writestr(name, text)


def main():
    app = QgsApplication([], False)
    app.initQgis()
    project = QgsProject.instance()
    project.setCrs(QgsCoordinateReferenceSystem("EPSG:3857"))
    project.setTitle("Interlagos")
    project.setBackgroundColor(QColor("#262626"))
    layers = []
    for name, file, where, symbol in LAYERS:
        layer = QgsVectorLayer(f"{ROOT.as_posix()}/data/{file}.geojson", name, "ogr")
        layer.setSubsetString(where)
        assert layer.isValid() and layer.featureCount() > 0, name
        style(layer, symbol)
        project.addMapLayer(layer)
        layers.insert(0, layer)
        print(f"{name:16} {layer.featureCount():5}")

    to_map = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"), project.crs(), project)
    extent = to_map.transformBoundingBox(QgsRectangle(-46.7072, -23.7082, -46.6865, -23.6948))
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent, project.crs()))
    path = ROOT / "qgis" / "interlagos.qgz"
    project.write(str(path))
    drop_user_details(path)

    def render(chosen, file, width, height, dpi):
        settings = QgsMapSettings()
        settings.setLayers(chosen)
        settings.setDestinationCrs(project.crs())
        settings.setBackgroundColor(QColor("#262626"))
        settings.setOutputSize(QSize(width, height))
        settings.setOutputDpi(dpi)
        settings.setExtent(extent)
        job = QgsMapRendererParallelJob(settings)
        job.start()
        job.waitForFinished()
        job.renderedImage().save(str(file))

    images = ROOT / "images" / "tutorial"
    render(layers, images / "qgis-map.png", 1800, 1270, 200)
    (ROOT / ".tmp").mkdir(exist_ok=True)
    for layer in layers:
        render([layer], ROOT / ".tmp" / f"layer-{layer.name().lower().replace(' ', '-')}.png", 900, 635, 110)
    project.clear()
    app.exitQgis()


if __name__ == "__main__":
    main()
