from datetime import date

import pytest

from cleaning.clean_transactions import (
    clean_transactions,
    find_duplicate_indexes,
    parse_amount,
    parse_date,
    validate_transaction,
)


def test_valid_transaction_has_no_errors(valid_transaction):
    assert validate_transaction(valid_transaction) == []


@pytest.mark.parametrize("amount", ["-10", "0", "abc", "", "nan", "inf"])
def test_invalid_amounts_are_rejected(valid_transaction, amount):
    valid_transaction["amount"] = amount
    value, error = parse_amount(valid_transaction)
    assert value is None
    assert error is not None


def test_missing_amount_column_is_rejected(valid_transaction):
    del valid_transaction["amount"]
    _, error = parse_amount(valid_transaction)
    assert error is not None


def test_parse_date_valid():
    parsed, error = parse_date({"transaction_date": "2026-05-06"})
    assert parsed == date(2026, 5, 6)
    assert error is None


@pytest.mark.parametrize(
    "value", ["2026-13-45", "2026-02-30", "06/05/2026", "2026-5-6", ""]
)
def test_parse_date_invalid(value):
    parsed, error = parse_date({"transaction_date": value})
    assert parsed is None
    assert error is not None


@pytest.mark.parametrize(
    "field, value, expected_error",
    [
        ("currency", "EUR", "Invalid currency"),
        ("transaction_status", "done", "Invalid transaction status"),
        ("category", "", "Invalid category"),
        ("customer_id", "", "Missing required field: customer_id"),
    ],
)
def test_validate_transaction_reports_error(
    valid_transaction, field, value, expected_error
):
    valid_transaction[field] = value
    assert expected_error in validate_transaction(valid_transaction)


def test_find_duplicate_indexes_marks_only_later_copies():
    rows = [{"transaction_id": "A"}, {"transaction_id": "B"}, {"transaction_id": "A"}]
    assert find_duplicate_indexes(rows) == {2}


def test_empty_ids_are_not_duplicates():
    rows = [{"transaction_id": ""}, {"transaction_id": ""}]
    assert find_duplicate_indexes(rows) == set()


def test_clean_transactions_splits_rows(valid_transaction):
    bad_currency = dict(valid_transaction, transaction_id="TXN-000002", currency="EUR")
    duplicate = dict(valid_transaction)

    clean, rejected = clean_transactions([valid_transaction, bad_currency, duplicate])

    assert len(clean) == 1
    assert clean[0]["amount"] == 583.32          # ya convertido a float
    assert len(rejected) == 2
    assert "Invalid currency" in rejected[0]["errors"]
    assert "Duplicate transaction_id" in rejected[1]["errors"]