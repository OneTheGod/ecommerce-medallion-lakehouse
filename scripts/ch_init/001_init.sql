CREATE DATABASE IF NOT EXISTS ecommerce_olap;

CREATE TABLE IF NOT EXISTS ecommerce_olap.raw_orders
(
    order_id String,
    customer_id String,
    product_id String,
    quantity UInt16,
    unit_price Float64,
    currency LowCardinality(String),
    status LowCardinality(String),
    event_date Date,
    event_ts DateTime64(3, 'UTC'),
    _ingested_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(event_ts)
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, order_id);

CREATE TABLE IF NOT EXISTS ecommerce_olap.raw_fx_rates
(
    rate_date Date,
    base_currency LowCardinality(String),
    target_currency LowCardinality(String),
    rate Float64,
    fetched_at DateTime64(3, 'UTC')
)
ENGINE = ReplacingMergeTree(fetched_at)
PARTITION BY toYYYYMM(rate_date)
ORDER BY (rate_date, target_currency);