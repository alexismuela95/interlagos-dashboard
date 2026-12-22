# Interlagos Grand Prix

This dashboard presents the 42 Formula 1 races held at Interlagos between 1973 and 2025, together with the layout of the circuit, its sectors and its turns. I designed it in Tableau, with the map prepared in QGIS and the results stored in PostgreSQL.

![Interlagos dashboard: turns per circuit, track map with sectors, race winners from 1973 to 2025, and wins by team and driver](images/interlagos-dashboard.png)

The original version is available on [Tableau Public](https://public.tableau.com/app/profile/bryan.muela/viz/InterlagosGPDataMap/engBrazilcircuit). This repository contains the data, the code and a tutorial that documents the complete process.

## Tutorial

| Page | Content |
|:--|:--|
| [1. The database](tutorial/1-database.md) | Loading F1DB into PostgreSQL and querying the winners |
| [2. The map](tutorial/2-map-data.md) | Sources of the track and the city, and their licenses |
| [3. The layers](tutorial/3-qgis.md) | Separation of the map into layers and symbology in QGIS |
| [4. The dashboard](tutorial/4-tableau.md) | Construction of the six sheets and assembly in Tableau |
| [5. The design](tutorial/5-design.md) | Criteria for colour, labels and order |

[![Map of Interlagos made in QGIS, with a colour for each layer](images/tutorial/qgis-map.png)](tutorial/3-qgis.md)

## Results

- McLaren and Ferrari have nine wins each. McLaren reached that number in 2025, with Norris.
- Schumacher is the driver with the most wins, with four. Verstappen, Hamilton and Vettel have three each.
- Interlagos has 15 turns. On the 2025 calendar, 15 of the 24 circuits have more.

## Colour code

| Part | Colour |
|:--|:--|
| Track | Blue, yellow and green mark sectors 1, 2 and 3 |
| Winners | From green (1973) to yellow (2025), the colours of Brazil |
| Wins by team and driver | The stronger the colour, the more recent the win |

## Reproduction in Python

```bash
pip install -r requirements.txt
python scripts/draw_dashboard.py
python -m pytest
```

The script uses the canvas (1750 x 750), font sizes and colours of the Tableau workbook. It also corrects some details of the original version: the turns axis starts at zero, some labels, the elevation (765 m), and the point on the small map, which now marks São Paulo over Natural Earth instead of Mapbox.

## Data

| File | Content |
|:--|:--|
| `winners.csv` | The 42 races held here from 1973 to 2025: year, driver and team |
| `turns.csv` | Number of turns of the 24 circuits of 2025 |
| `sectors.geojson` | The track, split into its three sectors |
| `turns.geojson` | The 15 turns, numbered |
| `areas.geojson`, `streets.geojson` | Buildings, grounds and streets around the circuit |
| `countries.geojson` | Outlines for the small map |

## Limitations

- The winners shown correspond to this race, not to the world championship.
- The race was not held here in 1978, from 1981 to 1989, or in 2020.

## Credits

Author: [Alexis Muela](https://github.com/alexismuela95)

- Results: [F1DB](https://github.com/f1db/f1db), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Track: [f1-circuits](https://github.com/bacinger/f1-circuits) by Tomislav Bacinger, MIT License. The division into sectors was added in this project.
- Surroundings: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, [ODbL](https://opendatacommons.org/licenses/odbl/1-0/)
- Country outlines: [Natural Earth](https://www.naturalearthdata.com), public domain

Code under the [MIT License](LICENSE). Independent project, not associated with Formula 1 or its teams.
