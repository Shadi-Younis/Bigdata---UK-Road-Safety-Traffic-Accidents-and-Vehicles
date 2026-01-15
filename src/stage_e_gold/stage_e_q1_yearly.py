# Author: Shadi-Ahmad
# Description: Stage E - Q1 (Yearly Trend + YoY Growth) -> Save to SQLite (GOLD)
# -------------------------------------------------

import os
import duckdb

# -------------------------------------------------
# Paths
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # .../src/stage_e_gold
SRC_DIR = os.path.dirname(BASE_DIR)                     # .../src
PROJECT_DIR = os.path.dirname(SRC_DIR)                  # .../bigDataProject

OUT_DIR = os.path.join(PROJECT_DIR, "out")

# DuckLake (FULL)
FULL_DIR = os.path.join(OUT_DIR, "lake_full")
LAKE_FILE = os.path.join(FULL_DIR, "my_full.ducklake")
LAKE_FILES_DIR = os.path.join(FULL_DIR, "my_full.ducklake.files")

# SQLite (GOLD)
GOLD_DIR = os.path.join(OUT_DIR, "gold_sqlite")
os.makedirs(GOLD_DIR, exist_ok=True)
SQLITE_FILE = os.path.join(GOLD_DIR, "gold.db")


def attach_ducklake(con: duckdb.DuckDBPyConnection) -> None:
    """Attach DuckLake database as schema 'lake'."""
    con.execute("INSTALL ducklake;")
    con.execute("LOAD ducklake;")
    con.execute(f"""
        ATTACH 'ducklake:{LAKE_FILE}'
        AS lake
        (DATA_PATH '{LAKE_FILES_DIR}', OVERRIDE_DATA_PATH TRUE);
    """)


def enable_sqlite_extension(con: duckdb.DuckDBPyConnection) -> None:
    """Enable DuckDB SQLite extension (to write into a .db file)."""
    con.execute("INSTALL sqlite;")
    con.execute("LOAD sqlite;")


def main():
    con = duckdb.connect()
    attach_ducklake(con)
    enable_sqlite_extension(con)

    # Attach SQLite database as a second DB inside DuckDB
    con.execute(f"ATTACH '{SQLITE_FILE}' AS sqlite_db (TYPE SQLITE);")

    # ---------------------------------------------
    # Q1: Yearly Trend + YoY Growth  -> GOLD table
    # ---------------------------------------------
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q1_yearly_trend;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q1_yearly_trend AS
        WITH yearly AS (
          SELECT
            CAST(Year AS INTEGER) AS Year,
            COUNT(*) AS accidents_count,
            SUM(CAST(Number_of_Casualties AS INTEGER)) AS total_casualties,
            AVG(CAST(Number_of_Vehicles AS DOUBLE)) AS avg_vehicles
          FROM lake.accidents_full
          GROUP BY 1
        )
        SELECT
          Year,
          accidents_count,
          total_casualties,
          avg_vehicles,
          ROUND(
            100.0 * (accidents_count - LAG(accidents_count) OVER (ORDER BY Year))
            / NULLIF(LAG(accidents_count) OVER (ORDER BY Year), 0),
            2
          ) AS yoy_growth_percent
        FROM yearly
        ORDER BY Year;
    """)

    # Sample table (for dashboard "example rows")
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q1_yearly_trend_sample;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q1_yearly_trend_sample AS
        SELECT *
        FROM sqlite_db.gold_q1_yearly_trend
        ORDER BY Year
        LIMIT 20;
    """)

    # Quick checks
    total_rows = con.execute("SELECT COUNT(*) FROM sqlite_db.gold_q1_yearly_trend;").fetchone()[0]
    sample_rows = con.execute("SELECT COUNT(*) FROM sqlite_db.gold_q1_yearly_trend_sample;").fetchone()[0]

    print("\n--- Q1 SAVED TO SQLITE (GOLD) ---")
    print("SQLite file:", SQLITE_FILE)
    print("gold_q1_yearly_trend rows       :", total_rows)
    print("gold_q1_yearly_trend_sample rows:", sample_rows)

    con.close()


if __name__ == "__main__":
    main()
