import pyarrow as pa
import pyarrow.parquet as pq

# Esquema explícito: los tipos no dependen de lo que contengan los datos
SCHEMA = pa.schema([
    ("transaction_id", pa.string()),
    ("transaction_date", pa.date32()),
    ("customer_id", pa.string()),
    ("transaction_type", pa.string()),
    ("category", pa.string()),
    ("amount", pa.float64()),
    ("currency", pa.string()),
    ("payment_method", pa.string()),
    ("transaction_status", pa.string()),
    ("merchant_id", pa.string()),
    ("exchange_rate_to_mxn", pa.float64()),
    ("amount_mxn", pa.float64()),
])


def save_parquet(rows, path, schema=SCHEMA):
    """Guarda filas ya convertidas en Parquet con un esquema explícito."""
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist(rows, schema=schema)
    pq.write_table(table, path)