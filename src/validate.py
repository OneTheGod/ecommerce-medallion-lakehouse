from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import boto3
import polars as pl
from pydantic import BaseModel, Field, ValidationError, field_validator


class OrderEvent(BaseModel):
    order_id: str = Field(min_length=3)
    customer_id: str = Field(min_length=1)
    product_id: str = Field(min_length=1)
    quantity: int = Field(ge=1)
    unit_price: float = Field(gt=0)
    currency: str
    status: str
    event_date: str
    event_ts: str

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        if v not in {"USD", "EUR", "UAH", "GBP"}:
            raise ValueError(f"Unsupported currency: {v}")
        return v


def validate_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid, quarantine, now_iso = [], [], datetime.now(timezone.utc).isoformat()
    for row in records:
        try:
            valid.append(OrderEvent.model_validate(row).model_dump())
        except ValidationError as exc:
            err_row = dict(row)
            err_row["error_reason"] = "; ".join(e["msg"] for e in exc.errors())
            err_row["quarantined_at"] = now_iso
            quarantine.append(err_row)
    return valid, quarantine


def write_parquet_local(rows: list[dict[str, Any]], out_path: Path) -> None:
    if not rows:
        return
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pl.DataFrame(rows).write_parquet(out_path)


def upload_parquet_to_minio(rows: list[dict[str, Any]], bucket: str, key: str) -> None:
    if not rows:
        return
    tmp_path = Path("data/tmp_batch.parquet")
    write_parquet_local(rows, tmp_path)
    client = boto3.client(
        "s3",
        endpoint_url=os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
        aws_access_key_id=os.getenv("MINIO_ROOT_USER", "minioadmin"),
        aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD", "minioadmin_secret"),
        region_name="us-east-1",
    )
    client.upload_file(str(tmp_path), bucket, key)
    tmp_path.unlink(missing_ok=True)


def run_validation_pipeline(input_jsonl: str, upload_s3: bool = False) -> dict[str, int]:
    raw_rows = [json.loads(line) for line in Path(input_jsonl).read_text(encoding="utf-8").splitlines() if line.strip()]
    valid, quarantine = validate_records(raw_rows)
    event_date = raw_rows[0]["event_date"] if raw_rows else datetime.now(timezone.utc).strftime("%Y-%m-%d")

    bronze_key = f"orders/event_date={event_date}/part-000.parquet"
    dlq_key = f"orders/event_date={event_date}/dlq-000.parquet"

    write_parquet_local(valid, Path("data/bronze") / bronze_key)
    write_parquet_local(quarantine, Path("data/quarantine") / dlq_key)

    if upload_s3:
        upload_parquet_to_minio(valid, os.getenv("MINIO_BUCKET_BRONZE", "bronze"), bronze_key)
        upload_parquet_to_minio(quarantine, os.getenv("MINIO_BUCKET_QUARANTINE", "quarantine"), dlq_key)

    return {"valid": len(valid), "quarantine": len(quarantine)}


if __name__ == "__main__":
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print("Validation stats:", run_validation_pipeline(f"data/raw/orders/event_date={today}/orders.jsonl"))