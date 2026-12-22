# 2. Download the map

[Back: the database](1-database.md) | [Next: layers in QGIS](3-qgis.md)

The map combines two sources: the track and its urban surroundings.

## The track

1. Open the [f1-circuits](https://github.com/bacinger/f1-circuits) repository by Tomislav Bacinger.
2. Go to the `circuits` folder and open `br-1940.geojson`. This file corresponds to Interlagos.
3. Use the download button and save the file.

A GeoJSON file is plain text with coordinates. This file contains a single line with the layout of the circuit.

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

## Licenses

The three sources are open, but each one has its own conditions. It is advisable to record them at the time of download.

| Source | License | Requirement |
|:--|:--|:--|
| f1-circuits | MIT | Keep the copyright notice |
| OpenStreetMap | ODbL | Write "© OpenStreetMap contributors", and share the derived data under ODbL |
| F1DB | CC BY 4.0 | Name the source and say what you changed |
