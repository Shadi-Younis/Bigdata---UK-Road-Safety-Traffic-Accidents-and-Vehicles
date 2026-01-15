# Author: Shadi-Ahmad
# Description: Stage B – Build FULL DuckLake (partitioned by year/month) using DuckDB via Python.
# --------------------------------------------

import os
import duckdb

# -------------------------------------------------
# Paths
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))      # src/
PROJECT_DIR = os.path.dirname(BASE_DIR)                    # bigDataProject/

ACC_CSV = os.path.join(PROJECT_DIR, "data_raw", "Accident_Information.csv")
VEH_CSV = os.path.join(PROJECT_DIR, "data_raw", "Vehicle_Information.csv")

OUT_DIR = os.path.join(PROJECT_DIR, "out")
FULL_DIR = os.path.join(OUT_DIR, "lake_full")

FULL_LAKE_FILE = os.path.join(FULL_DIR, "my_full.ducklake")
FULL_LAKE_FILES_DIR = os.path.join(FULL_DIR, "my_full.ducklake.files")


# -------------------------------------------------
# Helpers
# -------------------------------------------------
def ensure_dirs():
    os.makedirs(FULL_DIR, exist_ok=True)


def attach_ducklake(con):
    con.execute("INSTALL ducklake;")
    con.execute("LOAD ducklake;")
    con.execute(f"""
        ATTACH 'ducklake:{FULL_LAKE_FILE}'
        AS lake
        (DATA_PATH '{FULL_LAKE_FILES_DIR}', OVERRIDE_DATA_PATH true);
    """)


# -------------------------------------------------
# Build FULL lake
# -------------------------------------------------
def build_full_lake():
    con = duckdb.connect()
    attach_ducklake(con)

    # 1) Read accidents + parse Date
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW acc_raw AS
        SELECT
            *,
            CAST(Date AS DATE) AS accident_date
        FROM read_csv_auto('{ACC_CSV}', ALL_VARCHAR=TRUE);
    """)

    # 2) Create EMPTY full table, set partition, then insert ALL rows
    con.execute("DROP TABLE IF EXISTS lake.accidents_full;")
    con.execute("""
        CREATE TABLE lake.accidents_full AS
        SELECT * FROM acc_raw
        LIMIT 0;
    """)

    con.execute("""
        ALTER TABLE lake.accidents_full
        SET PARTITIONED BY (year(accident_date), month(accident_date));
    """)

    con.execute("""
        INSERT INTO lake.accidents_full
        SELECT * FROM acc_raw;
    """)

    # 3) Read vehicles (ignore bad lines/encoding issues)
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW veh_raw AS
        SELECT *
        FROM read_csv_auto('{VEH_CSV}', ALL_VARCHAR=TRUE, ignore_errors=true);
    """)

    # 4) Create EMPTY vehicles enriched full, set partition, then insert ALL joined rows
    con.execute("DROP TABLE IF EXISTS lake.vehicles_enriched_full;")
    con.execute("""
        CREATE TABLE lake.vehicles_enriched_full AS
        SELECT
            v.*,
            a.accident_date
        FROM veh_raw v
        JOIN lake.accidents_full a
          ON v.Accident_Index = a.Accident_Index
        LIMIT 0;
    """)

    con.execute("""
        ALTER TABLE lake.vehicles_enriched_full
        SET PARTITIONED BY (year(accident_date), month(accident_date));
    """)

    con.execute("""
        INSERT INTO lake.vehicles_enriched_full
        SELECT
            v.*,
            a.accident_date
        FROM veh_raw v
        JOIN lake.accidents_full a
          ON v.Accident_Index = a.Accident_Index;
    """)

    con.close()

    print(" FULL DuckLake created successfully!")
    print(" DuckLake file:", FULL_LAKE_FILE)
    print(" DuckLake files dir:", FULL_LAKE_FILES_DIR)


# -------------------------------------------------
# Main
# -------------------------------------------------
if __name__ == "__main__":
    ensure_dirs()
    build_full_lake()
