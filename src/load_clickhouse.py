from __future__ import annotations

import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

import clickhouse_connect
import polars as pl


def get_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "127.0.0.1"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        username=os.getenv("CLICKHOUSE_USER", "de_user"),
        password=os.getenv("CLICKHOUSE_PASSWORD", "de_secret"),
        database=os.getenv("CLICKHOUSE_DB", "ecommerce_olap"),
    )


def _parse_dt(val: str) -> datetime:
    dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def load_orders(parquet_path: Path, client) -> int:
    if not parquet_path.exists():
        raise FileNotFoundError(f"Bronze parquet not found: {parquet_path}")
    df = pl.read_parquet(parquet_path)
    rows = [
        (
            r["order_id"],
            r["customer_id"],
            r["product_id"],
            int(r["quantity"]),
            float(r["unit_price"]),
            r["currency"],
            r["status"],
            date.fromisoformat(r["event_date"]),
            _parse_dt(r["event_ts"]),
        )
        for r in df.to_dicts()
    ]
    client.insert(
        "raw_orders",
        rows,
        column_names=[
            "order_id",
            "customer_id",
            "product_id",
            "quantity",
            "unit_price",
            "currency",
            "status",
            "event_date",
            "event_ts",
        ],
    )
    return len(rows)


def load_fx_rates(fx_path: Path, client) -> int:
    if not fx_path.exists():
        raise FileNotFoundError(f"FX json not found: {fx_path}")
    payload = json.loads(fx_path.read_text(encoding="utf-8"))
    now_utc = datetime.now(timezone.utc)

    if isinstance(payload, list):
        rows = [
            (
                date.fromisoformat(item["rate_date"]),
                item.get("base_currency", "USD"),
                item["target_currency"],
                float(item["rate"]),
                _parse_dt(item["fetched_at"]) if "fetched_at" in item else now_utc,
            )
            for item in payload
        ]
    else:
        r_date = date.fromisoformat(payload.get("rate_date", now_utc.strftime("%Y-%m-%d")))
        base = payload.get("base_currency") or payload.get("base", "USD")
        fetched = _parse_dt(payload["fetched_at"]) if "fetched_at" in payload else now_utc
        rates = payload.get("rates", {})
        rows = [(r_date, base, cur, float(val), fetched) for cur, val in rates.items()]

    if not rows:
        return 0

    client.insert(
        "raw_fx_rates",
        rows,
        column_names=["rate_date", "base_currency", "target_currency", "rate", "fetched_at"],
    )
    return len(rows)


if __name__ == "__main__":
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ch = get_client()
    orders_cnt = load_orders(Path(f"data/bronze/orders/event_date={today}/part-000.parquet"), ch)
    fx_cnt = load_fx_rates(Path(f"data/raw/fx/rate_date={today}/fx.json"), ch)
    print(f"Loaded into ClickHouse -> raw_orders: {orders_cnt}, raw_fx_rates: {fx_cnt}")