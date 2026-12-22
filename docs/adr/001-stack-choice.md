# ADR-001: Вибір стеку для E-Commerce Medallion Lakehouse

- **Контекст:** Потрібен відтворюваний портфоліо-проєкт рівня Middle Data Engineer на локальному ПК (16 ГБ RAM, Windows) з акцентом на OLAP, якість даних та ідемпотентність.
- **Рішення:** MinIO (Bronze Parquet) + ClickHouse (`ReplacingMergeTree`, партиції, Materialized Views) + `dbt-clickhouse` + Polars/Pydantic + Metabase + GitHub Actions.
- **Наслідки:** ClickHouse дає колоночні патерни без складності MPP-кластера, а важкий Spark/Kafka кластер винесено за межі базового Compose.
