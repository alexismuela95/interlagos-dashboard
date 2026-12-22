# 1. Load the Formula 1 database

[Back to the start](../README.md) | [Next: the map](2-map-data.md)

In this part, I load the Formula 1 results into a local PostgreSQL database and export the two CSV tables used by the dashboard. If you only want the dashboard, skip this page: the two tables are already in [`data/`](../data).

## What you need

- PostgreSQL installed locally (with `createdb` and `psql` available in your terminal).
- Python with `psycopg2` if you want to run the export script.
- The latest edition of F1DB, from its [releases page](https://github.com/f1db/f1db/releases). License: CC BY 4.0.

## Load F1DB into PostgreSQL

Warning: the F1DB SQL file starts by deleting existing tables with `DROP TABLE`. Always load it into a new, empty database so you do not overwrite anything else.

1. Download `f1db-sql-postgresql-single-inserts.zip` from the latest release and unzip it. You should see `f1db-sql-postgresql-single-inserts.sql` in the extracted folder.
2. On Windows, open Command Prompt (`cmd`) and set UTF-8 encoding before running PostgreSQL commands so driver names like `Häkkinen` do not break:
   ```cmd
   set PGCLIENTENCODING=UTF8
   ```
   The prompt returns with no output.
3. Create a new empty database named `f1`:
   ```cmd
   createdb -U postgres f1
   ```
   PostgreSQL prompts for your `postgres` password if needed and creates the empty database.
4. Load the SQL file into `f1`:
   ```cmd
   psql -U postgres -d f1 -1 -v ON_ERROR_STOP=1 -f f1db-sql-postgresql-single-inserts.sql
   ```
   You will see `NOTICE` lines saying `"does not exist, skipping"` at the start. That is normal because the script drops tables before creating them. At the end, the command finishes without errors.

## How the tables connect

F1DB has 30 tables. The dashboard needs five:

![Diagram of the five tables: circuit joins race, and race, driver and constructor join race_data](../images/tutorial/tables.png)


- `race`: one row per Grand Prix race.
- `race_data`: one row per driver, race, and result type.
- `driver`: driver details such as last name.
- `constructor`: team details such as team name.
- `circuit`: circuit details such as the number of turns.

They connect through four ID matches:

- `race.circuit_id = circuit.id`
- `race_data.race_id = race.id`
- `race_data.driver_id = driver.id`
- `race_data.constructor_id = constructor.id`

## Understand the SQL queries

Both queries live in [`scripts/f1db_queries.sql`](../scripts/f1db_queries.sql). This one finds the winners:

```sql
SELECT r.year, d.last_name AS driver, c.name AS team
FROM race r
JOIN race_data   x ON x.race_id = r.id AND x.type = 'RACE_RESULT' AND x.position_number = 1
JOIN driver      d ON d.id = x.driver_id
JOIN constructor c ON c.id = x.constructor_id
WHERE r.circuit_id = 'interlagos' AND r.year <= 2025
ORDER BY r.year;
```

Line by line:

1. `SELECT r.year, d.last_name AS driver, c.name AS team`: picks the race year, the driver's last name as `driver`, and the team name as `team`.
2. `FROM race r`: starts from the `race` table, using `r` as a short alias.
3. `JOIN race_data x ON x.race_id = r.id AND x.type = 'RACE_RESULT' AND x.position_number = 1`: links each race to its results (`x`), keeping only official race results (`RACE_RESULT`) in first place (`position_number = 1`).
4. `JOIN driver d ON d.id = x.driver_id`: looks up the winning driver in `driver` (`d`).
5. `JOIN constructor c ON c.id = x.constructor_id`: looks up the winning team in `constructor` (`c`).
6. `WHERE r.circuit_id = 'interlagos' AND r.year <= 2025`: keeps only races held at Interlagos up to 2025.
7. `ORDER BY r.year;`: sorts the winners from 1973 to 2025.

The `turns` query is shorter:

1. `SELECT c.id AS circuit, c.turns`: picks the circuit identifier as `circuit` and its turn count.
2. `FROM race r`: starts from the `race` table (`r`).
3. `JOIN circuit c ON c.id = r.circuit_id`: matches each race to its circuit record (`c`).
4. `WHERE r.year = 2025`: keeps only circuits on the 2025 calendar.
5. `ORDER BY c.turns DESC, c.id DESC;`: sorts circuits from most turns to fewest, breaking ties in reverse alphabetical order.

## Export and verify the CSV files

1. Run the export script from the repository root, passing your PostgreSQL connection string:
   ```cmd
   python scripts/export_f1db.py "dbname=f1 host=localhost user=postgres"
   ```
   The terminal should print:
   ```text
   winners 42 rows
   turns 24 rows
   ```
2. Open `data/winners.csv` and `data/turns.csv` to confirm the files exist. You should see 42 race winners (starting with `1973,Fittipaldi,Lotus`) and 24 circuits for 2025 (with `interlagos,15`).

**Why the latest edition:** F1DB is corrected over time. The November 2025 edition gave Montreal 13 turns, and later ones give 14.
