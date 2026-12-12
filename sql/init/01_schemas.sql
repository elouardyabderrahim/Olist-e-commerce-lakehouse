CREATE SCHEMA IF NOT EXISTS raw; -- the 9 CSV files as-is
CREATE SCHEMA IF NOT EXISTS staging;  -- cleaned data (dbt)
CREATE SCHEMA IF NOT EXISTS marts;  -- business-facing models (the sales mart, built as a star schema)