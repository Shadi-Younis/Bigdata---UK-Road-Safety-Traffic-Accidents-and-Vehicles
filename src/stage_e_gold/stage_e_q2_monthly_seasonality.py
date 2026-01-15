# Author: Shadi-Ahmad
# Description: Stage E - Q2 (Monthly Seasonality) -> Save to SQLite (GOLD)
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
    con.execute("INSTALL ducklake;")
    con.execute("LOAD ducklake;")
    con.execute(f"""
        ATTACH 'ducklake:{LAKE_FILE}'
        AS lake
        (DATA_PATH '{LAKE_FILES_DIR}', OVERRIDE_DATA_PATH TRUE);
    """)


def enable_sqlite_extension(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("INSTALL sqlite;")
    con.execute("LOAD sqlite;")


def main():
    con = duckdb.connect()
    attach_ducklake(con)
    enable_sqlite_extension(con)

    con.execute(f"ATTACH '{SQLITE_FILE}' AS sqlite_db (TYPE SQLITE);")

    # ---------------------------------------------
    # Q2: Monthly Seasonality -> GOLD table
    # ---------------------------------------------
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q2_monthly_seasonality;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q2_monthly_seasonality AS
        WITH monthly AS (
          SELECT
            CAST(year(accident_date) AS INTEGER) AS Year,
            CAST(month(accident_date) AS INTEGER) AS Month,
            COUNT(*) AS accidents_count
          FROM lake.accidents_full
          WHERE accident_date IS NOT NULL
          GROUP BY 1, 2
        )
        SELECT
          Year,
          Month,
          accidents_count,

          ROUND(
            100.0 * accidents_count
            / NULLIF(SUM(accidents_count) OVER (PARTITION BY Year), 0),
            2
          ) AS pct_of_year,

          DENSE_RANK() OVER (PARTITION BY Year ORDER BY accidents_count DESC) AS month_rank_in_year,

          ROUND(AVG(accidents_count) OVER (PARTITION BY Month), 2) AS avg_accidents_for_that_month

        FROM monthly
        ORDER BY Year, Month;
    """)

    # Sample table
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q2_monthly_seasonality_sample;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q2_monthly_seasonality_sample AS
        SELECT *
        FROM sqlite_db.gold_q2_monthly_seasonality
        ORDER BY Year, Month
        LIMIT 36;
    """)

    total_rows = con.execute(
        "SELECT COUNT(*) FROM sqlite_db.gold_q2_monthly_seasonality;"
    ).fetchone()[0]

    sample_rows = con.execute(
        "SELECT COUNT(*) FROM sqlite_db.gold_q2_monthly_seasonality_sample;"
    ).fetchone()[0]

    print("\n--- Q2 SAVED TO SQLITE (GOLD) ---")
    print("SQLite file:", SQLITE_FILE)
    print("gold_q2_monthly_seasonality rows       :", total_rows)
    print("gold_q2_monthly_seasonality_sample rows:", sample_rows)

    con.close()


if __name__ == "__main__":
    main()
