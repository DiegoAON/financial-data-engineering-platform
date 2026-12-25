from datetime import date

import pyarrow as pa
import pyarrow.parquet as pq

from cleaning.clean_transactions import convert_types
from storage.parquet_writer import SCHEMA, save_parquet


def test_parquet_has_expected_schema(valid_transaction, tmp_path):
    path = tmp_path / "out.parquet"
    save_parquet([convert_types(valid_transaction)], path)

    table = pq.read_table(path)
    assert table.schema.equals(SCHEMA)
    assert table.schema.field("transaction_date").type == pa.date32()
    assert table.schema.field("amount").type == pa.float64()


def test_parquet_roundtrip_keeps_values(valid_transaction, tmp_path):
    path = tmp_path / "out.parquet"
    save_parquet([convert_types(valid_transaction)], path)

    row = pq.read_table(path).to_pylist()[0]
    assert row["transaction_id"] == "TXN-000001"
    assert row["transaction_date"] == date(2026, 5, 6)
    assert row["amount"] == 583.32


def test_parquet_with_no_rows_keeps_schema(tmp_path):
    path = tmp_path / "empty.parquet"
    save_parquet([], path)

    table = pq.read_table(path)
    assert table.num_rows == 0
    assert table.schema.equals(SCHEMA)