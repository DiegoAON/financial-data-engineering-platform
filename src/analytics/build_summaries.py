from collections import defaultdict

import pyarrow as pa

from config import (
    CATEGORY_SUMMARY_PATH,
    DAILY_SUMMARY_PATH,
    MERCHANT_SUMMARY_PATH,
    PAYMENT_METHOD_SUMMARY_PATH,
)
from storage.parquet_writer import save_parquet

# Decisión de negocio: solo las transacciones completadas cuentan como dinero movido.
COMPLETED_STATUS = "completed"

# Una tabla por dimensión de análisis. Cada una se guarda en su propia carpeta.
SUMMARY_TABLES = [
    {
        "name": "daily_summary",
        "key": "transaction_date",
        "key_type": pa.date32(),
        "path": DAILY_SUMMARY_PATH,
        "sort_by_amount": False,
    },
    {
        "name": "category_summary",
        "key": "category",
        "key_type": pa.string(),
        "path": CATEGORY_SUMMARY_PATH,
        "sort_by_amount": True,
    },
    {
        "name": "payment_method_summary",
        "key": "payment_method",
        "key_type": pa.string(),
        "path": PAYMENT_METHOD_SUMMARY_PATH,
        "sort_by_amount": True,
    },
    {
        "name": "merchant_summary",
        "key": "merchant_id",
        "key_type": pa.string(),
        "path": MERCHANT_SUMMARY_PATH,
        "sort_by_amount": True,
    },
]


def summary_schema(key, key_type):
    return pa.schema([
        (key, key_type),
        ("transaction_count", pa.int64()),
        ("completed_count", pa.int64()),
        ("completed_amount_mxn", pa.float64()),
        ("avg_completed_amount_mxn", pa.float64()),
    ])


def build_summary(rows, key, sort_by_amount=False):
    """Agrupa las filas por `key` y calcula conteos y montos en MXN."""
    groups = defaultdict(lambda: {"transactions": 0, "completed": 0, "amount": 0.0})

    for row in rows:
        group = groups[row[key]]
        group["transactions"] += 1
        if row["transaction_status"] == COMPLETED_STATUS:
            group["completed"] += 1
            group["amount"] += row["amount_mxn"]

    summary = []
    for group_key, group in groups.items():
        completed = group["completed"]
        summary.append({
            key: group_key,
            "transaction_count": group["transactions"],
            "completed_count": completed,
            "completed_amount_mxn": round(group["amount"], 2),
            "avg_completed_amount_mxn": (
                round(group["amount"] / completed, 2) if completed else None
            ),
        })

    if sort_by_amount:
        summary.sort(key=lambda r: (-r["completed_amount_mxn"], str(r[key])))
    else:
        summary.sort(key=lambda r: r[key])

    return summary


def build_and_save_analytics(clean_rows):
    """Construye y guarda todas las tablas. Devuelve {tabla: número de filas}."""
    results = {}
    for table in SUMMARY_TABLES:
        summary = build_summary(clean_rows, table["key"], table["sort_by_amount"])
        schema = summary_schema(table["key"], table["key_type"])
        save_parquet(summary, table["path"], schema)
        results[table["name"]] = len(summary)
    return results