"""
02_build_database.py
--------------------
Loads the raw CSVs into a SQLite database (data/processed/oppal.db) using the
schema in sql/schema.sql. Demonstrates the load step of an ETL pipeline.
"""

import os
import sqlite3
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(BASE, "data", "raw")
DB = os.path.join(BASE, "data", "processed", "oppal.db")
SCHEMA = os.path.join(BASE, "sql", "schema.sql")


def main():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    if os.path.exists(DB):
        os.remove(DB)

    obs = pd.read_csv(os.path.join(RAW, "carnivore_observations.csv"))
    past = pd.read_csv(os.path.join(RAW, "alpine_pastures.csv"))
    dep = pd.read_csv(os.path.join(RAW, "oppal_deployments.csv"))

    conn = sqlite3.connect(DB)
    with open(SCHEMA) as f:
        conn.executescript(f.read())

    obs.to_sql("observations", conn, if_exists="append", index=False)
    past.to_sql("pastures", conn, if_exists="append", index=False)
    dep.to_sql("deployments", conn, if_exists="append", index=False)

    for t in ["observations", "pastures", "deployments"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t:14s}: {n} rows")

    conn.commit()
    conn.close()
    print(f"Database built -> {DB}")


if __name__ == "__main__":
    main()
