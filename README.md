# Interlagos Grand Prix

**Every Formula 1 race held at Interlagos from 1973 to 2025 on one screen: the track, its turns and who won.** Idea and design by Alexis Muela.

![Interlagos dashboard: turns per circuit, track map with sectors, race winners from 1973 to 2025, and wins by team and driver](images/interlagos-dashboard.png)

[See the original on Tableau Public](https://public.tableau.com/app/profile/bryan.muela/viz/InterlagosGPDataMap/engBrazilcircuit).

I designed it in Tableau, with the map prepared in QGIS and the results in PostgreSQL. This repository has the data, the code and a tutorial to build it from zero.

## Tutorial

| Page | You will learn to |
|:--|:--|
| [1. The database](tutorial/1-database.md) | Load F1DB in PostgreSQL and find every winner with SQL |
| [2. The map](tutorial/2-map-data.md) | Download the track and the city, with their licenses |
| [3. The layers](tutorial/3-qgis.md) | Split the map in QGIS and give each layer its colour |
| [4. The dashboard](tutorial/4-tableau.md) | Build the six sheets and put them together in Tableau |
| [5. The story](tutorial/5-design.md) | Choose colours, labels and order so it reads at a glance |

[![Map of Interlagos made in QGIS, with a colour for each layer](images/tutorial/qgis-map.png)](tutorial/3-qgis.md)

## What it shows

- **McLaren and Ferrari are tied at nine wins.** Norris brought McLaren level in 2025.
- **Schumacher is the only driver with four.** Verstappen, Hamilton and Vettel have three each.
- **Interlagos has 15 turns.** On the 2025 calendar, 15 of the 24 circuits have more.

## How to read it

| Part | Colour |
|:--|:--|
| Track | Blue, yellow and green mark sectors 1, 2 and 3 |
| Winners | From green (1973) to yellow (2025), the colours of Brazil |
| Wins by team and driver | The stronger the colour, the more recent the win |

## Redraw it with code

```bash
pip install -r requirements.txt
python scripts/draw_dashboard.py
python -m pytest
```

The script uses the canvas (1750 x 750), font sizes and colours of the Tableau workbook. It also corrects a few details of the original: the turns axis starts at zero, some labels, the elevation (765 m), and the point on the small map, which now marks São Paulo over Natural Earth instead of Mapbox.

## The data

| File | What it holds |
|:--|:--|
| `winners.csv` | The 42 races held here from 1973 to 2025: year, driver and team |
| `turns.csv` | Number of turns of the 24 circuits of 2025 |
| `sectors.geojson` | The track, split into its three sectors |
| `turns.geojson` | The 15 turns, numbered |
| `areas.geojson`, `streets.geojson` | Buildings, grounds and streets around the circuit |
| `countries.geojson` | Outlines for the small map |

## Read it with care

- "Winners" are the winners of this race, not the world champions.
- The race was not held here in 1978, from 1981 to 1989, or in 2020.

## Credits

Idea, design and dashboard by [Alexis Muela](https://github.com/alexismuela95), civil engineer working with data.

- Results: [F1DB](https://github.com/f1db/f1db), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Track: [f1-circuits](https://github.com/bacinger/f1-circuits) by Tomislav Bacinger, MIT License. I split it into sectors.
- Surroundings: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, [ODbL](https://opendatacommons.org/licenses/odbl/1-0/)
- Country outlines: [Natural Earth](https://www.naturalearthdata.com), public domain

Code under the [MIT License](LICENSE). This is an independent project, not associated with Formula 1 or its teams.
