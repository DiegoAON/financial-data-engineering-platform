import csv
import math
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data" / "raw" / "transactions_dirty.csv"
CLEAN_PATH = BASE_DIR / "data" / "processed" / "transactions_clean.csv"
REJECTED_PATH = BASE_DIR / "data" / "processed" / "transactions_rejected.csv"


def load_transactions(path):
    with open(path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def save_csv(rows, path, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


VALID_TRANSACTION_TYPES = ["payment", "refund", "transfer"]

VALID_CATEGORIES = [
    "groceries",
    "electronics",
    "transport",
    "entertainment",
    "utilities",
    "other",
]

VALID_CURRENCIES = ["MXN", "USD"]

VALID_PAYMENT_METHODS = [
    "credit_card",
    "debit_card",
    "bank_transfer",
    "cash",
]

VALID_STATUSES = ["completed", "pending", "rejected"]


def is_valid_category(transaction, field, valid_values):
    value = transaction.get(field, "")
    return value != "" and value in valid_values


def parse_amount(transaction):
    """Devuelve (monto, None) si es válido, o (None, motivo) si no."""
    try:
        amount = float(transaction.get("amount"))
    except (ValueError, TypeError):
        return None, "amount no es un número"

    if not math.isfinite(amount):
        return None, "amount no es finito (nan o inf)"

    if amount <= 0:
        return None, "amount debe ser mayor que 0"

    return amount, None


def validate_required_fields(transaction):
    required_fields = [
        "transaction_id",
        "transaction_date",
        "customer_id",
        "merchant_id",
    ]

    errors = []

    for field in required_fields:
        value = transaction.get(field) or ""
        if value.strip() == "":
            errors.append(f"Missing required field: {field}")

    return errors


def validate_transaction(transaction):
    errors = []

    errors.extend(validate_required_fields(transaction))

    if not is_valid_category(transaction, "transaction_type", VALID_TRANSACTION_TYPES):
        errors.append("Invalid transaction type")

    if not is_valid_category(transaction, "category", VALID_CATEGORIES):
        errors.append("Invalid category")

    if not is_valid_category(transaction, "currency", VALID_CURRENCIES):
        errors.append("Invalid currency")

    if not is_valid_category(transaction, "payment_method", VALID_PAYMENT_METHODS):
        errors.append("Invalid payment method")

    if not is_valid_category(transaction, "transaction_status", VALID_STATUSES):
        errors.append("Invalid transaction status")

    _, amount_error = parse_amount(transaction)
    if amount_error:
        errors.append(amount_error)

        # Si la fecha está vacía, ya se reportó en validate_required_fields
    if (transaction.get("transaction_date") or "").strip() != "":
        _, date_error = parse_date(transaction)
        if date_error:
            errors.append(date_error)

    return errors


def find_duplicate_indexes(transactions):
    """Devuelve los índices de las filas cuyo transaction_id ya apareció antes."""
    seen = set()
    duplicates = set()

    for i, row in enumerate(transactions):
        transaction_id = row.get("transaction_id") or ""

        # Un ID vacío ya se reporta como campo faltante; no es un duplicado
        if transaction_id == "":
            continue

        if transaction_id in seen:
            duplicates.add(i)
        else:
            seen.add(transaction_id)

    return duplicates


def clean_transactions(transactions):
    clean_rows = []
    rejected_rows = []

    duplicate_indexes = find_duplicate_indexes(transactions)

    # Recorrer todas las transacciones
    for i, row in enumerate(transactions):
        # Validar la transacción
        errors = validate_transaction(row)

        if i in duplicate_indexes:
            errors.append("Duplicate transaction_id")

        if errors:
            # Si tiene errores, agregarla a rejected_rows (con el motivo)
            rejected_row = dict(row)
            rejected_row["errors"] = "; ".join(errors)
            rejected_rows.append(rejected_row)
        else:
            # Si no tiene errores, convertir tipos y agregarla a clean_rows
            clean_rows.append(convert_types(row))

    return clean_rows, rejected_rows

def parse_date(transaction):
    """Devuelve (fecha, None) si es válida, o (None, motivo) si no."""
    value = transaction.get("transaction_date") or ""

    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return None, "transaction_date no tiene formato válido YYYY-MM-DD"

    # Exige el formato exacto (rechaza "2026-5-6")
    if parsed.strftime("%Y-%m-%d") != value:
        return None, "transaction_date no tiene formato válido YYYY-MM-DD"

    return parsed.date(), None

def convert_types(transaction):
    """Convierte una fila validada a sus tipos definitivos."""
    converted = dict(transaction)

    converted["transaction_date"], _ = parse_date(transaction)
    converted["amount"], _ = parse_amount(transaction)
    converted["exchange_rate_to_mxn"] = float(transaction["exchange_rate_to_mxn"])
    converted["amount_mxn"] = float(transaction["amount_mxn"])

    return converted

if __name__ == "__main__":
    rows = load_transactions(INPUT_PATH)
    clean_rows, rejected_rows = clean_transactions(rows)

    fieldnames = list(rows[0].keys())
    save_csv(clean_rows, CLEAN_PATH, fieldnames)
    save_csv(rejected_rows, REJECTED_PATH, fieldnames + ["errors"])

    print("Total:", len(rows))
    print("Limpias:", len(clean_rows))
    print("Rechazadas:", len(rejected_rows))
    print("Limpias guardadas en:", CLEAN_PATH)
    print("Rechazadas guardadas en:", REJECTED_PATH)
    for value in ["2026-05-06", "2026-13-45", "2026-02-30", "06/05/2026", "2026-5-6", ""]:
        print(repr(value), "->", parse_date({"transaction_date": value}))

    print(type(clean_rows[0]["amount"]), type(clean_rows[0]["transaction_date"]))