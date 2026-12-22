# 2. Download the map

[Back: the database](1-database.md) | [Next: layers in QGIS](3-qgis.md)

The map needs two things: the track, and the city around it.

## The track

1. Open the [f1-circuits](https://github.com/bacinger/f1-circuits) repository by Tomislav Bacinger.
2. Go to the `circuits` folder and open `br-1940.geojson`. That is Interlagos.
3. Use the download button and save the file.

A GeoJSON file is plain text with coordinates. This one holds a single line: the shape of the circuit.

## The city

The streets and buildings come from [OpenStreetMap](https://www.openstreetmap.org).

1. Search for `Autódromo José Carlos Pace` and zoom until you see the whole circuit.
2. Click **Export**, at the top of the page.
3. Click **Manually select a different area** and draw the rectangle, or type these limits:

| Side | Value |
|:--|:--|
| North | -23.6930 |
| South | -23.7100 |
| West | -46.7072 |
| East | -46.6690 |

4. Click **Export**. If the page says there are too many objects, use the **Overpass API** link just below. It gives the same file and allows larger areas.
5. Rename the file to `interlagos.osm`.

**Check:** the file opens in a text editor and its first lines mention OpenStreetMap and ODbL.

## Before you publish

Free to use does not mean free of rules. Write down each source while you download, not at the end.

| Source | License | What it asks for |
|:--|:--|:--|
| f1-circuits | MIT | Keep the copyright notice |
| OpenStreetMap | ODbL | Write "© OpenStreetMap contributors", and share the derived data under ODbL |
| F1DB | CC BY 4.0 | Name the source and say what you changed |
