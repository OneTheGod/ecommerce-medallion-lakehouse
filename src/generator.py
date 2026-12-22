from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


def generate_orders(
    event_date: str,
    n_orders: int = 500,
    seed: int = 42,
    output_path: str | None = None,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    base_dt = datetime.fromisoformat(f"{event_date}T12:00:00+00:00")
    currencies = ["USD", "EUR", "UAH"]
    categories = ["electronics", "audio", "home", "gaming", "accessories"]
    statuses = ["paid", "shipped", "completed", "refunded"]

    rows: list[dict[str, Any]] = []
    for i in range(n_orders):
        order_id = f"ORD-{event_date.replace('-', '')}-{i:05d}"
        customer_id = f"CUST-{rng.randint(1, 120):04d}"
        product_id = f"PROD-{rng.randint(1, 60):03d}"
        qty = rng.randint(1, 4)
        unit_price = round(rng.uniform(15.0, 1200.0), 2)
        currency = rng.choice(currencies)
        ts = base_dt + timedelta(minutes=rng.randint(-720, 720))

        # ~6% "брудних" записів для тестування DLQ
        roll = rng.random()
        if roll < 0.015:
            unit_price = -abs(unit_price)
        elif roll < 0.03:
            currency = "INVALID"
        elif roll < 0.045:
            customer_id = ""
        elif roll < 0.06:
            qty = 0

        rows.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "product_id": product_id,
                "quantity": qty,
                "unit_price": unit_price,
                "currency": currency,
                "status": rng.choice(statuses),
                "event_date": event_date,
                "event_ts": ts.isoformat(),
            }
        )

    # Дублікати (late-arriving / retry)
    for idx in rng.sample(range(len(rows)), k=max(1, n_orders // 40)):
        dup = dict(rows[idx])
        dup["event_ts"] = (datetime.now(timezone.utc)).isoformat()
        rows.append(dup)

    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    return rows


if __name__ == "__main__":
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = f"data/raw/orders/event_date={today}/orders.jsonl"
    data = generate_orders(today, output_path=out)
    print(f"Generated {len(data)} rows -> {out}")
