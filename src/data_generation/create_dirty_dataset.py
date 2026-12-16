import csv
import random
import copy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_PATH = BASE_DIR / "data" / "raw" / "transactions.csv"
OUTPUT_PATH = BASE_DIR / "data" / "raw" / "transactions_dirty.csv"

def load_transactions(path):
    with open(path, "r", newline="", encoding="UTF-8") as file:
        reader = csv.DictReader(file)
        return list(reader)

BLANKABLE_FIELDS = [
    "transaction_date",
    "customer_id",
    "transaction_type",
    "category",
    "amount",
    "currency",
    "payment_method",
    "transaction_status",
    "merchant_id",
]

ERRORS_PER_TYPE = 10  # filas nuevas por cada tipo de error

INVALID_CURRENCIES = ["EUR", "PESOS", "US$", "XXX"]
INVALID_STATUSES = ["done", "unknown", "in_progress", "failed"]


def next_id_number(transactions):
    """Devuelve el siguiente número de ID disponible (TXN-001001, ...)."""
    return max(int(r["transaction_id"].split("-")[1]) for r in transactions) + 1


def introduce_errors(transactions):
    if len(transactions) < ERRORS_PER_TYPE:
        raise ValueError(
            f"Se necesitan al menos {ERRORS_PER_TYPE} transacciones; "
            f"se recibieron {len(transactions)}."
        )

    dirty_transactions = copy.deepcopy(transactions)
    new_rows = []
    next_id = next_id_number(transactions)

    def new_dirty_row():
        """Copia de una fila limpia al azar, con un ID nuevo."""
        nonlocal next_id
        row = copy.deepcopy(random.choice(transactions))
        row["transaction_id"] = f"TXN-{next_id:06d}"
        next_id += 1
        return row

    # 1. Campos en blanco
    for _ in range(ERRORS_PER_TYPE):
        row = new_dirty_row()
        row[random.choice(BLANKABLE_FIELDS)] = ""
        new_rows.append(row)

    # 2. Montos negativos
    for _ in range(ERRORS_PER_TYPE):
        row = new_dirty_row()
        row["amount"] = f"-{row['amount'].lstrip('-')}"
        new_rows.append(row)

    # 3. Monedas inválidas
    for _ in range(ERRORS_PER_TYPE):
        row = new_dirty_row()
        row["currency"] = random.choice(INVALID_CURRENCIES)
        new_rows.append(row)

    # 4. Estados inválidos
    for _ in range(ERRORS_PER_TYPE):
        row = new_dirty_row()
        row["transaction_status"] = random.choice(INVALID_STATUSES)
        new_rows.append(row)

    # 5. Duplicados (conservan el mismo transaction_id)
    for row in random.sample(transactions, ERRORS_PER_TYPE):
        new_rows.append(copy.deepcopy(row))

    dirty_transactions.extend(new_rows)
    return dirty_transactions

def save_transactions(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        

if __name__ == "__main__":
    random.seed(42)

    rows = load_transactions(INPUT_PATH)
    dirty_rows = introduce_errors(rows)
    save_transactions(dirty_rows, OUTPUT_PATH)

    print("Registros originales:", len(rows))
    print("Registros modificados:", len(dirty_rows))
    print("Registros agregados:", len(dirty_rows) - len(rows))