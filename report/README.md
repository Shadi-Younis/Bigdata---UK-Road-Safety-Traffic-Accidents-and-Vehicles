# Big Data Project – DuckLake Data Lake  
**Stages B + C**

## Author

- **Name:** Ahmad Marana  
  **Student ID:** 206772410

- **Name:** shadi younes  
  **Student ID:** 325129385 
---

## 1. Project Overview

This project implements a **Data Lake** using **DuckDB + DuckLake** on a real-world
large dataset.  
The goal is to demonstrate how raw CSV data can be transformed into a partitioned,
queryable Data Lake and validated using SQL.

The project is divided into two stages:

- **Stage B** – Building the Data Lake (Sample + Full)
- **Stage C** – SQL-based validation and exploration

---

## 2. Dataset Description

The dataset is based on **UK Road Safety – Accidents and Vehicles**.

### Raw data location
data_raw/

### Files
- `Accident_Information.csv` – accident-level data  
- `Vehicle_Information.csv` – vehicle-level data  

### Data characteristics
- Accident date and time
- Location and road information
- Accident severity and conditions
- Vehicle and driver details
- The two datasets are linked by `Accident_Index`

---

## 3. Project Structure

bigDataProject/
├── data_raw/ # Original CSV files
├── out/
│ ├── lake_sample/ # Sample DuckLake (not submitted)
│ └── lake_full/ # Full DuckLake (not submitted)
├── src/
│ ├── build_lake.py # Stage B – build sample DuckLake
│ ├── build_full_lake.py # Stage B – build full DuckLake
│ └── stage_c_sql_checks.py # Stage C – SQL validation
├── README.md
└── STAGE_C_REPORT.md

---

## 4. Stage B – Data Lake Construction

### 4.1 Data Lakes Created

Two DuckLake instances were created:

#### Sample Data Lake
- Used for development and fast testing
- Contains a fixed number of accidents sampled per year

#### Full Data Lake
- Contains the complete dataset
- Used for all final SQL validation and reporting

Each DuckLake contains two tables:
- `accidents_sample` / `accidents`
- `vehicles_enriched_sample` / `vehicles_enriched`

---

### 4.2 Partitioning Strategy

The data is stored using **partitioning on date columns**, as required.

Partition choice:
- **Year**
- **Month**

Partition hierarchy:
year=YYYY/
└── month=MM/

This design:
- Improves query performance for time-based queries
- Keeps the number of partitions reasonable
- Matches the temporal nature of the data

---

### 4.3 Sample Data Generation

For the **sample DuckLake**:
- A fixed number of accidents were sampled **per year**
- Vehicles were joined only for sampled accidents
- Sampling was implemented using SQL window functions

This ensures:
- Temporal coverage across years
- Smaller dataset for fast testing and validation

---

## 5. Stage C – SQL Validation and Exploration

Stage C validates that the Data Lake is correct, complete, and queryable.

All checks are implemented in:
src/stage_c_sql_checks.py

### 5.1 SQL Checks Performed

The following validations were executed on both **sample** and **full** DuckLake:
- Table discovery

```sql
SHOW TABLES;
```
- Row counts
```sql
SELECT COUNT(*) FROM lake.<table>;
```
- NULL value analysis
```sql
SELECT SUM(column IS NULL) FROM lake.<table>;
```
- Data inspection
```sql
SELECT * FROM lake.<table> LIMIT 10;
```