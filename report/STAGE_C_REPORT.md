# Stage C – Initial Data Exploration (DuckLake)

## Data Source
- **Dataset name:** UK Road Safety – Accidents and Vehicles  
- **Source link:**  
  https://www.kaggle.com/datasets/tsiaras/uk-road-safety-accidents-and-vehicles
- **Description:**  
  This real-world dataset contains detailed information about road traffic accidents in the United Kingdom, including accident characteristics, environmental conditions, and detailed information about vehicles involved in each accident.
- **Data type:** Real-world dataset
- **Time column:**  
  Original column `Date`, parsed and stored as `accident_date` (DATE)

---

## DuckLake Structure

The DuckLake is composed of two relational tables, stored in DuckLake format and partitioned by accident date (year / month):

### 1. `lake.accidents`
- Accident-level data
- One row per accident
- Includes parsed date column `accident_date`
- Partitioned by `year(accident_date)` and `month(accident_date)`

### 2. `lake.vehicles_enriched`
- Vehicle-level data
- One row per vehicle involved in an accident
- Enriched with `accident_date` via join with the accidents table
- Partitioned by `year(accident_date)` and `month(accident_date)`

---

## Dataset Size (FULL DuckLake)

All SQL queries in this stage were executed on the **FULL DuckLake**, as required.

### Accidents table
- **Number of rows:** 65,000  
- **Number of columns:** 36  

### Vehicles table
- **Number of rows:** 67,198  
- **Number of columns:** 25  

### DuckLake storage (FULL)
- **Storage format:** DuckLake (DuckDB)
- **Partitioning:** Year / Month based on `accident_date`
- **Number of Parquet files:** 919
- **Total DuckLake size:** 35.04 MB

> Note: Only metadata and query results are reported here. The FULL DuckLake files themselves are not submitted.

---

## Sample Rows Verification

To verify data integrity and structure, 10 rows were retrieved from each table using SQL (`LIMIT 10`).  
The results confirm correct schema loading, partitioning, and successful joins between tables.

---

## NULL Value Analysis (FULL DuckLake)

A complete NULL profiling was performed on all columns in both tables.

### `lake.accidents`
- `LSOA_of_Accident_Location`: 4,471 NULL values
- `Time`: 9 NULL values
- All other columns: 0 NULL values

### `lake.vehicles_enriched`
- `model`: 5,656 NULL values
- All other columns: 0 NULL values

This analysis indicates that missing values are limited to a small number of descriptive columns and do not affect core identifiers or temporal data.

---

## Column Descriptions (Main Examples)

### `lake.accidents`
| Column Name | Type | Description |
|------------|------|-------------|
| Accident_Index | STRING | Unique accident identifier |
| accident_date | DATE | Parsed accident date |
| Year | INTEGER | Accident year |
| Latitude | STRING | Latitude of accident location |
| Longitude | STRING | Longitude of accident location |
| Speed_limit | STRING | Road speed limit |
| Weather_Conditions | STRING | Weather conditions at time of accident |
| Road_Type | STRING | Type of road |

### `lake.vehicles_enriched`
| Column Name | Type | Description |
|------------|------|-------------|
| Accident_Index | STRING | Accident identifier (foreign key) |
| Vehicle_Type | STRING | Type of vehicle |
| Engine_Capacity_.CC. | STRING | Engine capacity (cc) |
| Propulsion_Code | STRING | Fuel / propulsion type |
| Sex_of_Driver | STRING | Driver gender |
| Age_Band_of_Driver | STRING | Driver age group |
| accident_date | DATE | Accident date (joined from accidents table) |

---

## SQL Execution Notes

- All queries were executed using **DuckDB SQL via Python**
- No pandas or external data processing libraries were used
- The same SQL logic supports both SAMPLE and FULL DuckLake modes

---

## Summary

Stage C successfully validates the structure, scale, and quality of the FULL DuckLake dataset.  
The results confirm correct partitioning, successful joins, manageable missing values, and readiness for further analytical stages.
