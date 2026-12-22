# ecommerce-medallion-lakehouse
![CI](https://github.com/OneTheGod/ecommerce-medallion-lakehouse/actions/workflows/ci.yml/badge.svg)
End-to-end **Medallion Lakehouse** portfolio project optimized for local execution on 16 GB RAM (Windows + Docker Desktop).

## Architecture

```text
Synthetic Orders (JSONL) + Live FX API (JSON)
        │
        ▼
Python Validation (Pydantic + Polars)
   ├── Valid records    ──► data/bronze/orders/ (Parquet, partitioned by event_date)
   └── Invalid records  ──► data/quarantine/orders/ (DLQ Parquet + error_reason)
        │
        ▼
ClickHouse (ecommerce_olap)
   ├── raw_orders / raw_fx_rates   (ReplacingMergeTree, monthly partitions)
   ├── silver_orders               (deduplicated via FINAL + USD normalization)
   └── gold_daily_revenue          (daily orders, items, revenue_usd, AOV)
        │
        ▼
Metabase BI (http://localhost:3000)
![Metabase Dashboard](docs/metabase_dashboard.png)
