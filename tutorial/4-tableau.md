# 4. Build the dashboard in Tableau

[Back: layers in QGIS](3-qgis.md) | [Next: the design](5-design.md)

The dashboard is composed of six sheets, numbered in the figure:

![The dashboard with six numbered areas: 1 turns, 2 country, 3 map, 4 winners, 5 team victories, 6 driver victories](../images/tutorial/sheets.png)

The dashboard was developed in Tableau 2024.2. With the CSV files, the free version, [Tableau Public](https://public.tableau.com), is sufficient.

## Connect the data sources

The original workbook uses five data sources: the local `f1` PostgreSQL database and four GeoJSON files from `data/` (`areas.geojson`, `streets.geojson`, `sectors.geojson`, and `turns.geojson`). Without PostgreSQL, or with Tableau Public (which does not connect to it), connect to `data/winners.csv` and `data/turns.csv` instead.

1. Open Tableau 2024.2 and connect to PostgreSQL (`f1`), or open `winners.csv` and `turns.csv` as Text files.
2. Add the four spatial files (`areas.geojson`, `streets.geojson`, `sectors.geojson`, `turns.geojson`) using Spatial file connections. All five sources appear in the Data pane.
3. If you use PostgreSQL, join the tables as in [page 1](1-database.md). Then filter **on each sheet**, not on the whole source: `circuit_id = interlagos`, `type = RACE_RESULT` and `position_number = 1` for the wins, and `year = 2025` for the turns. The CSV files are already filtered.

## Build the six sheets

### Sheet 3: map

1. Create a sheet named `map`. Using `areas.geojson`, double-click `Geometry`. A map of the circuit surroundings appears.
2. Drag `Geometry` from `streets.geojson`, then `sectors.geojson`, and then `turns.geojson` onto the canvas, dropping each one on `Add a Marks Layer`. All four spatial layers stack on the same map.
3. Order the layers from bottom to top: `areas`, `streets`, `sectors`, `turns`. Set `areas` to grey `#4E4E4E` with a black border, and `streets` to black. On `sectors`, place `sector` on `Color` with `1` as `#1BA3C6`, `2` as `#FEDD00`, and `3` as `#0E9F3F`.
4. Open `Map > Background Maps > None`. The default base map disappears, leaving only your circuit layers.

### Sheet 4: winners

Create a sheet named `winners`. Set the mark type to `Text`, drag `year`, `driver`, and `team` onto `Text`, and place `year` on `Color` using a continuous green-to-yellow palette. The sheet shows the 42 winners coloured from green (1973) to yellow (2025).

### Sheet 5: team victories

Create a sheet named `team victories`. Place `team` on `Rows` and the count of races on `Columns`, with mark type `Bar`. Drag `year` to `Detail` as a dimension, so each win becomes a segment. Drag it again to `Color` and `Label`, and drag `driver` to `Label`. Each team bar splits into individual win segments labeled with year and driver.

### Sheet 6: driver victories

Create a sheet named `driver victories`. Use the same bar setup with `driver` on `Rows`, and filter to drivers with 3 or more wins. Only drivers with at least 3 Interlagos wins remain.

### Sheet 1: turns

Create a sheet named `turns`. Place `circuit` on `Rows` and `SUM(turns)` on `Columns`, set mark type to `Bar`, and sort in descending order. The 2025 circuits appear ranked from most turns at the top to fewest at the bottom.

### Sheet 2: country

Create a sheet named `country`. With `countries.geojson`, double-click `Geometry`, put `name` on `Detail`, and colour Brazil in green and the rest in dark grey.

## Assemble the dashboard

1. Create a new dashboard and set its size to `1750 x 750` px. Set the objects to `Floating`, so they can overlap.
2. Drag the `map` sheet onto the canvas and resize it to fill the entire `1750 x 750` area. The track and its surroundings cover the background.
3. Where each panel will sit, add a `Blank` object with a black background and about 50% opacity. Then float `winners`, `team victories`, `driver victories`, `turns`, and `country` on top of them.
4. For each floating sheet, set the background to transparent via `Format > Shading > None`. The map remains visible behind the translucent panels.

## Before publishing

1. If you connected to PostgreSQL, create an extract, so that the dashboard does not depend on the database.
2. Open the `.twb` file in a text editor and search for `password`, `username` and `server`. Do not share the file if it contains credentials.
3. By default, workbooks saved to Tableau Public are visible to everyone.
