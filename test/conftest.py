import pytest


@pytest.fixture
def valid_transaction():
    return {
        "transaction_id": "TXN-000001",
        "transaction_date": "2026-05-06",
        "customer_id": "CUST-058",
        "transaction_type": "payment",
        "category": "other",
        "amount": "583.32",
        "currency": "MXN",
        "payment_method": "credit_card",
        "transaction_status": "completed",
        "merchant_id": "MER-035",
        "exchange_rate_to_mxn": "1.0",
        "amount_mxn": "583.32",
    }