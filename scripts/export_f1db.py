"""Run f1db_queries.sql on a local F1DB database and save one CSV per query.

Usage: python scripts/export_f1db.py "dbname=f1 host=localhost user=YOUR_USER"
"""
import csv
import re
import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    sql = (ROOT / "scripts" / "f1db_queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"-- name: (\w+)\n", sql)[1:]
    with psycopg2.connect(sys.argv[1]) as connection:
        connection.set_session(readonly=True)
        connection.set_client_encoding("UTF8")
        with connection.cursor() as cursor:
            for name, query in zip(parts[::2], parts[1::2]):
                cursor.execute(query)
                rows = cursor.fetchall()
                with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file, lineterminator="\n")
                    writer.writerow([column.name for column in cursor.description])
                    writer.writerows(rows)
                print(name, len(rows), "rows")


if __name__ == "__main__":
    main()
