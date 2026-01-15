# Author: Shadi - Ahmad
# Description: Stage B – Build DuckLake sample (partitioned by year/month)
# --------------------------------------------

import os
import duckdb

BASE_DIR = os.path.dirname(os.path.abspath(__file__))      # src/
PROJECT_DIR = os.path.dirname(BASE_DIR)                    # bigDataProject/

ACC_CSV = os.path.join(PROJECT_DIR, "data_raw", "Accident_Information.csv")
VEH_CSV = os.path.join(PROJECT_DIR, "data_raw", "Vehicle_Information.csv")

OUT_DIR = os.path.join(PROJECT_DIR, "out")
SAMPLE_DIR = os.path.join(OUT_DIR, "lake_sample")

SAMPLE_LAKE_FILE = os.path.join(SAMPLE_DIR, "my_sample.ducklake")
SAMPLE_LAKE_FILES_DIR = os.path.join(SAMPLE_DIR, "my_sample.ducklake.files")


def ensure_dirs():
    os.makedirs(SAMPLE_DIR, exist_ok=True)


def final_stage_b_check():
    con = duckdb.connect()
    attach_ducklake(con)

    print("\n--- STAGE B FINAL CHECK ---")

    print("Accidents rows:",
          con.execute("SELECT COUNT(*) FROM lake.accidents_sample").fetchone()[0])

    print("Vehicles rows:",
          con.execute("SELECT COUNT(*) FROM lake.vehicles_enriched_sample").fetchone()[0])

    con.close()

    print("\nDuckLake folder structure:")
    for root, dirs, files in os.walk(SAMPLE_LAKE_FILES_DIR):
        if "year=" in root or "month=" in root:
            print(root)


def attach_ducklake(con):
    con.execute("INSTALL ducklake;")
    con.execute("LOAD ducklake;")
    con.execute(f"""
        ATTACH 'ducklake:{SAMPLE_LAKE_FILE}'
        AS lake
        (DATA_PATH '{SAMPLE_LAKE_FILES_DIR}', OVERRIDE_DATA_PATH true);
    """)


def build_sample_lake(sample_accidents_per_year=5000):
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

    # 2) Sample accidents per year
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW acc_sample AS
        SELECT *
        FROM (
            SELECT
                *,
                row_number() OVER (PARTITION BY Year ORDER BY random()) AS rn
            FROM acc_raw
        )
        WHERE rn <= {sample_accidents_per_year};
    """)

    # 3) Create EMPTY lake table, set partition, then insert
    con.execute("DROP TABLE IF EXISTS lake.accidents_sample;")
    con.execute("""
        CREATE TABLE lake.accidents_sample AS
        SELECT * FROM acc_sample
        LIMIT 0;
    """)

    con.execute("""
        ALTER TABLE lake.accidents_sample
        SET PARTITIONED BY (year(accident_date), month(accident_date));
    """)

    con.execute("""
        INSERT INTO lake.accidents_sample
        SELECT * FROM acc_sample;
    """)

    # 4) Read vehicles (ignore bad lines / bad encoding rows)
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW veh_raw AS
        SELECT *
        FROM read_csv_auto('{VEH_CSV}', ALL_VARCHAR=TRUE, ignore_errors=true);
    """)

    # 5) Create EMPTY table for vehicles_enriched_sample, set partition, then insert
    con.execute("DROP TABLE IF EXISTS lake.vehicles_enriched_sample;")
    con.execute("""
        CREATE TABLE lake.vehicles_enriched_sample AS
        SELECT
            v.*,
            a.accident_date
        FROM veh_raw v
        JOIN lake.accidents_sample a
          ON v.Accident_Index = a.Accident_Index
        LIMIT 0;
    """)

    con.execute("""
        ALTER TABLE lake.vehicles_enriched_sample
        SET PARTITIONED BY (year(accident_date), month(accident_date));
    """)

    con.execute("""
        INSERT INTO lake.vehicles_enriched_sample
        SELECT
            v.*,
            a.accident_date
        FROM veh_raw v
        JOIN lake.accidents_sample a
          ON v.Accident_Index = a.Accident_Index;
    """)

    con.close()

    print(" Sample DuckLake created successfully!")
    print(" DuckLake file:", SAMPLE_LAKE_FILE)
    print(" DuckLake files dir:", SAMPLE_LAKE_FILES_DIR)


if __name__ == "__main__":
    ensure_dirs()
    build_sample_lake(sample_accidents_per_year=5000)
    # Optional check:
    # final_stage_b_check()
