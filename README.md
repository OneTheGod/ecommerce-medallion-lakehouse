# ecommerce-medallion-lakehouse
![CI](https://github.com/OneTheGod/ecommerce-medallion-lakehouse/actions/workflows/ci.yml/badge.svg)
End-to-end **Medallion Lakehouse** portfolio project optimized for local execution on 16 GB RAM (Windows + Docker Desktop).

## 1. Problem
Raw multi-currency orders with malformed records cannot be queried directly for analytics.  
This pipeline validates incoming data, isolates bad records in a DLQ, and normalizes revenue to USD for BI reporting.

## 2. Stack
Python (`Polars`, `Pydantic`), ClickHouse, `dbt-clickhouse`, Metabase, PostgreSQL, Docker Compose.

## 3. Architecture
<img width="2688" height="1512" alt="Gemini_Generated_Image_c46fe8e427932506" src="https://github.com/user-attachments/assets/f4c78d5f-b208-464f-9de0-5bf4443d385b" />



* **Ingestion:** Order events (JSONL) + Live FX API (JSON)
* **Validation (Bronze / DLQ):** Valid records → `data/bronze/orders/` (Parquet) | Invalid → `data/quarantine/orders/` (`error_reason`)
* **ClickHouse (`ecommerce_olap`):** `raw_orders` / `raw_fx_rates` →
* → **Silver**(`silver_orders`: deduplication + USD conversion) →
* → **Gold** (`gold_daily_revenue`: orders, items, revenue USD, AOV) →
* → **BI:** Interactive Metabase dashboard

## 4. Result
Metabase revenue dashboard built from **2 data sources** (JSONL orders + Live FX API), backed by **8 passing data quality tests** in `dbt-clickhouse`.
## Note on Airflow
Due to local hardware constraints (16 GB RAM), running the full Airflow stack in Docker alongside ClickHouse and Metabase was avoided. The DAG is provided in dags/ as a production-ready reference blueprint.
