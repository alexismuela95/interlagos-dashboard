# 3. Split the map into layers with QGIS

[Back: the map](2-map-data.md) | [Next: the dashboard in Tableau](4-tableau.md)

One file from OpenStreetMap mixes everything: houses, lakes, avenues and footpaths. To give each thing its colour, first put each thing in its own layer.

![Eight small maps, each with one layer: grounds, green areas, water, buildings, minor streets, main streets, track by sector and turns](../images/tutorial/layers.png)

The finished project is [`qgis/interlagos.qgz`](../qgis/interlagos.qgz). Open it with [QGIS](https://qgis.org) to follow along.

## Open the data

1. Go to **Layer > Add Layer > Add Vector Layer** and choose `interlagos.osm`.
2. QGIS asks which parts to load. Choose **multipolygons** (areas) and **lines** (streets).
3. Add `br-1940.geojson` the same way.

**Check:** the track falls exactly over the streets of the circuit.

## Keep only what you need

1. For each OpenStreetMap layer, use **Vector > Geoprocessing Tools > Clip** with a rectangle a little larger than your map.
2. Right-click the result, then **Export > Save Features As**. Choose GeoJSON and EPSG:4326.

I went from 45,016 areas to 7,994. The dashboard loads faster and looks the same.

## One layer per theme

OpenStreetMap describes each object with tags, such as `building` or `highway`. A filter on those tags separates the themes.

1. Duplicate the layer: right-click, then **Duplicate Layer**.
2. Right-click the copy, choose **Filter**, and write the condition.
3. Rename the copy, and give it its colour in **Properties > Symbology**.

| Layer | Filter | Colour |
|:--|:--|:--|
| Buildings | `"building" IS NOT NULL` | `#7D7D7D` |
| Water | `"natural" IN ('water', 'wetland')` | `#2A5A75` |
| Green areas | `"building" IS NULL AND ("leisure" IN ('park', 'pitch') OR "landuse" IN ('grass', 'forest') OR "natural" IN ('scrub', 'wood'))` | `#33683F` |
| Grounds | What is left: no `building`, no `natural`, and none of the green areas | `#474747` |
| Main streets | `"highway" IN ('primary', 'secondary', 'tertiary')` | `#A08A5A` |
| Minor streets | `"highway" NOT IN ('raceway', 'primary', 'secondary', 'tertiary')` | `#5C5C5C` |

The order matters: areas at the bottom, then streets, then the track, then the turns.

## The three sectors

The track arrives as one line. To colour it by sector:

1. Turn on editing for the track layer.
2. Use **Edit > Split Features** and draw a short line across the track where each sector ends.
3. Open the attribute table, add a field called `sector`, and write 1, 2 or 3 in each piece.
4. In **Symbology**, choose **Categorized**, pick `sector`, and click **Classify**.

| Sector | Colour |
|:--|:--|
| 1 | `#1BA3C6` |
| 2 | `#FEDD00` |
| 3 | `#0E9F3F` |

## The turns

1. Create a new point layer with a whole-number field called `turn`.
2. Place 15 points on the track, in driving order.
3. In **Properties > Labels**, choose **Single Labels** and the field `turn`.

## The result

![Map of Interlagos: grey buildings, green areas, blue water, ochre avenues, and the track in blue, yellow and green with its 15 turns](../images/tutorial/qgis-map.png)

This map has a colour for each theme, which helps you check the layers. In the dashboard I went back to greys, because there the track must win. Page [5](5-design.md) explains why.

Export areas, streets, track and turns as GeoJSON. Those are the files in [`data/`](../data).

To repeat everything with code: [`scripts/build_map.py`](../scripts/build_map.py) cleans the layers and [`qgis/build_project.py`](../qgis/build_project.py) builds the project.
