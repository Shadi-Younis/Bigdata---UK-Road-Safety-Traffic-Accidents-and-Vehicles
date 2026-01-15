# Author: Shadi-Ahmad
# Description: Stage E - Q3 (Weather & Light) -> Save to SQLite (GOLD)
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
    # Q3: Weather & Light -> GOLD table
    # ---------------------------------------------
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q3_weather_light;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q3_weather_light AS
        WITH base AS (
          SELECT
            CAST(Year AS INTEGER) AS Year,
            COALESCE(NULLIF(TRIM(Weather_Conditions), ''), 'Unknown') AS Weather_Conditions,
            COALESCE(NULLIF(TRIM(Light_Conditions), ''), 'Unknown') AS Light_Conditions
          FROM lake.accidents_full
        ),
        agg AS (
          SELECT
            Year,
            Weather_Conditions,
            Light_Conditions,
            COUNT(*) AS accidents_count
          FROM base
          GROUP BY 1, 2, 3
        ),
        ranked AS (
          SELECT
            Year,
            Weather_Conditions,
            Light_Conditions,
            accidents_count,
            ROUND(
              100.0 * accidents_count
              / NULLIF(SUM(accidents_count) OVER (PARTITION BY Year), 0),
              2
            ) AS pct_in_year,
            DENSE_RANK() OVER (PARTITION BY Year ORDER BY accidents_count DESC) AS rank_in_year
          FROM agg
        )
        SELECT *
        FROM ranked
        WHERE rank_in_year <= 5
        ORDER BY Year, rank_in_year;
    """)

    # Sample table
    con.execute("DROP TABLE IF EXISTS sqlite_db.gold_q3_weather_light_sample;")
    con.execute("""
        CREATE TABLE sqlite_db.gold_q3_weather_light_sample AS
        SELECT *
        FROM sqlite_db.gold_q3_weather_light
        ORDER BY Year, rank_in_year
        LIMIT 30;
    """)

    total_rows = con.execute(
        "SELECT COUNT(*) FROM sqlite_db.gold_q3_weather_light;"
    ).fetchone()[0]

    sample_rows = con.execute(
        "SELECT COUNT(*) FROM sqlite_db.gold_q3_weather_light_sample;"
    ).fetchone()[0]

    print("\n--- Q3 SAVED TO SQLITE (GOLD) ---")
    print("SQLite file:", SQLITE_FILE)
    print("gold_q3_weather_light rows       :", total_rows)
    print("gold_q3_weather_light_sample rows:", sample_rows)

    con.close()


if __name__ == "__main__":
    main()
