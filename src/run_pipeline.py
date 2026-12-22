from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from src.fx_ingest import fetch_and_save_fx
from src.generator import generate_orders
from src.load_clickhouse import get_client, load_fx_rates, load_orders
from src.validate import run_validation_pipeline


def run_all(event_date: str | None = None) -> None:
    target_date = event_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")

    print(f"[1/4] Generating orders for {target_date}...")
    generate_orders(target_date)

    print(f"[2/4] Fetching FX rates for {target_date}...")
    fetch_and_save_fx(target_date)

    raw_orders = f"data/raw/orders/event_date={target_date}/orders.jsonl"
    print("[3/4] Validating records (Bronze + DLQ)...")
    stats = run_validation_pipeline(raw_orders, upload_s3=False)
    print(f"      Validation stats: {stats}")

    print("[4/4] Loading into ClickHouse...")
    ch = get_client()
    orders_cnt = load_orders(Path(f"data/bronze/orders/event_date={target_date}/part-000.parquet"), ch)
    fx_cnt = load_fx_rates(Path(f"data/raw/fx/rate_date={target_date}/fx.json"), ch)
    print(f"      Loaded -> raw_orders: {orders_cnt}, raw_fx_rates: {fx_cnt}")


if __name__ == "__main__":
    run_all()