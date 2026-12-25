import pytest

from cleaning.clean_transactions import clean_transactions
from data_generation.create_dirty_dataset import ERRORS_PER_TYPE, introduce_errors

NUM_ERROR_TYPES = 5


def make_rows(valid_transaction, n):
    """Crea n filas válidas con IDs distintos."""
    return [
        dict(valid_transaction, transaction_id=f"TXN-{i:06d}")
        for i in range(1, n + 1)
    ]


def test_introduce_errors_adds_expected_rows(valid_transaction):
    rows = make_rows(valid_transaction, 100)
    dirty = introduce_errors(rows)
    assert len(dirty) == 100 + ERRORS_PER_TYPE * NUM_ERROR_TYPES


def test_introduce_errors_does_not_modify_input(valid_transaction):
    rows = make_rows(valid_transaction, 100)
    snapshot = [dict(r) for r in rows]
    introduce_errors(rows)
    assert rows == snapshot


def test_introduce_errors_needs_enough_rows(valid_transaction):
    rows = make_rows(valid_transaction, ERRORS_PER_TYPE - 1)
    with pytest.raises(ValueError):
        introduce_errors(rows)


def test_cleaning_catches_every_injected_error(valid_transaction):
    """Prueba de integración: el limpiador detecta todo lo que el generador inyecta."""
    rows = make_rows(valid_transaction, 100)
    dirty = introduce_errors(rows)

    clean, rejected = clean_transactions(dirty)

    assert len(clean) == 100
    assert len(rejected) == ERRORS_PER_TYPE * NUM_ERROR_TYPES