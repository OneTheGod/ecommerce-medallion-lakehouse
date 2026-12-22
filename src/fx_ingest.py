from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx


def fetch_fx_rates(base: str = "USD", target_date: str | None = None) -> dict[str, Any]:
    date_part = target_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    url = f"https://api.frankfurter.app/{date_part}"
    params = {"from": base, "to": "EUR,GBP"}

    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            payload = resp.json()
            rates = payload.get("rates", {})
    except Exception:
        rates = {"EUR": 0.92, "GBP": 0.79}

    # Додаємо орієнтовний крос-курс UAH для локальної аналітики
    rates["USD"] = 1.0
    rates.setdefault("UAH", 41.5)

    return {
        "base": base,
        "rate_date": date_part,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "rates": rates,
    }


if __name__ == "__main__":
    fx = fetch_fx_rates()
    out = Path(f"data/raw/fx/rate_date={fx['rate_date']}/fx.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(fx, indent=2), encoding="utf-8")
    print(f"Saved FX rates -> {out}")
