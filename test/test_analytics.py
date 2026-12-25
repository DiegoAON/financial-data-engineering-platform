from datetime import date

import pytest
import pyarrow as pa
import pyarrow.parquet as pq

from analytics.build_summaries import build_summary, summary_schema
from storage.parquet_writer import save_parquet


def make_row(**overrides):
    row = {
        "transaction_date": date(2026, 5, 6),
        "category": "groceries",
        "payment_method": "cash",
        "merchant_id": "MER-001",
        "transaction_status": "completed",
        "amount_mxn": 100.0,
    }
    row.update(overrides)
    return row


@pytest.fixture
def rows():
    return [
        make_row(amount_mxn=100.0),
        make_row(amount_mxn=50.0),
        make_row(amount_mxn=999.0, transaction_status="pending"),
        make_row(
            transaction_date=date(2026, 5, 7),
            category="transport",
            amount_mxn=20.0,
            transaction_status="rejected",
        ),
    ]


def test_daily_summary_counts_and_amounts(rows):
    result = build_summary(rows, "transaction_date")

    assert result == [
        {
            "transaction_date": date(2026, 5, 6),
            "transaction_count": 3,
            "completed_count": 2,
            "completed_amount_mxn": 150.0,
            "avg_completed_amount_mxn": 75.0,
        },
        {
            "transaction_date": date(2026, 5, 7),
            "transaction_count": 1,
            "completed_count": 0,
            "completed_amount_mxn": 0.0,
            "avg_completed_amount_mxn": None,
        },
    ]


def test_only_completed_transactions_add_money(rows):
    # La transacción pendiente de 999 no debe sumar al monto
    result = build_summary(rows, "category")
    groceries = next(r for r in result if r["category"] == "groceries")
    assert groceries["completed_amount_mxn"] == 150.0


def test_sort_by_amount_puts_largest_first(rows):
    result = build_summary(rows, "category", sort_by_amount=True)
    assert [r["category"] for r in result] == ["groceries", "transport"]


@pytest.mark.parametrize(
    "key", ["transaction_date", "category", "payment_method", "merchant_id"]
)
def test_every_transaction_is_counted_once(rows, key):
    result = build_summary(rows, key)
    assert sum(r["transaction_count"] for r in result) == len(rows)


def test_all_tables_have_the_same_total_amount(rows):
    totals = {
        key: round(
            sum(r["completed_amount_mxn"] for r in build_summary(rows, key)), 2
        )
        for key in ["transaction_date", "category", "payment_method", "merchant_id"]
    }
    assert len(set(totals.values())) == 1


def test_empty_input_gives_empty_summary():
    assert build_summary([], "category") == []


def test_summary_parquet_roundtrip(rows, tmp_path):
    path = tmp_path / "daily.parquet"
    schema = summary_schema("transaction_date", pa.date32())
    save_parquet(build_summary(rows, "transaction_date"), path, schema)

    table = pq.read_table(path)
    assert table.schema.equals(schema)
    assert table.to_pylist()[1]["avg_completed_amount_mxn"] is None