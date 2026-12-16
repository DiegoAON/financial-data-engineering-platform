import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Reproducibilidad
random.seed(42)

# Cantidad de registros
TOTAL_TRANSACTIONS = 1000

# Ruta de salida: <raíz del proyecto>/data/raw/transactions.csv
OUTPUT_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "transactions.csv"

# Columnas del dataset
FIELDS = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "transaction_type",
    "category",
    "amount",
    "currency",
    "payment_method",
    "transaction_status",
    "merchant_id",
    "exchange_rate_to_mxn",
    "amount_mxn",
]

# Valores permitidos
TRANSACTION_TYPES = ["payment", "refund", "transfer"]
CATEGORIES = ["groceries", "electronics", "transport", "entertainment", "utilities", "other"]
CURRENCIES = ["MXN", "USD"]
PAYMENT_METHODS = ["credit_card", "debit_card", "bank_transfer", "cash"]
TRANSACTION_STATUSES = ["completed", "pending", "rejected"]

# Rango de montos por categoría (más realista que un rango único)
AMOUNT_RANGES = {
    "groceries": (50, 2500),
    "electronics": (500, 25000),
    "transport": (20, 800),
    "entertainment": (80, 3000),
    "utilities": (150, 4000),
    "other": (30, 5000),
}

#Conversión
USD_TO_MXN = 17.50

# Periodo de generación de datos
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 12, 9)


def random_date():
    days_range = (END_DATE - START_DATE).days
    date = START_DATE + timedelta(days=random.randint(0, days_range))
    return date.date().isoformat()  # YYYY-MM-DD


def generate_transaction(transaction_number):
    category = random.choice(CATEGORIES)
    low, high = AMOUNT_RANGES[category]

    # 1. Importe base siempre en MXN (los rangos están definidos en pesos)
    base_amount_mxn = random.uniform(low, high)

    # 2. Moneda de la transacción
    currency = random.choices(CURRENCIES, weights=[85, 15])[0]

    # 3. Si es USD, convertir el importe base a dólares
    if currency == "USD":
        exchange_rate = USD_TO_MXN
        amount = round(base_amount_mxn / USD_TO_MXN, 2)
    else:
        exchange_rate = 1.0
        amount = round(base_amount_mxn, 2)

    amount_mxn = round(amount * exchange_rate, 2)

    return {
        "transaction_id": f"TXN-{transaction_number:06d}",
        "transaction_date": random_date(),
        "customer_id": f"CUST-{random.randint(1, 200):03d}",
        "transaction_type": random.choices(TRANSACTION_TYPES, weights=[70, 10, 20])[0],
        "category": category,
        "amount": amount,
        "currency": currency,
        "payment_method": random.choice(PAYMENT_METHODS),
        "transaction_status": random.choices(TRANSACTION_STATUSES, weights=[80, 12, 8])[0],
        "merchant_id": f"MER-{random.randint(1, 50):03d}",
        "exchange_rate_to_mxn": exchange_rate,
        "amount_mxn": amount_mxn,
    }


def generate_dataset(total):
    return [generate_transaction(i) for i in range(1, total + 1)]


def save_to_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    transactions = generate_dataset(TOTAL_TRANSACTIONS)
    save_to_csv(transactions, OUTPUT_PATH)
    print(f"{len(transactions)} transacciones guardadas en {OUTPUT_PATH}")