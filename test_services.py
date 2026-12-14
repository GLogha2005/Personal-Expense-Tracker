
import unittest
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

from services import (
    validate_transaction,
    add_transaction,
    view_transactions,
    get_transaction,
    update_transaction,
    delete_transaction
)


class TestTransactionValidation(unittest.TestCase):

    def test_valid_transaction(self):
        self.assertTrue(
            validate_transaction(
                500, "Food", "Expense", date.today()
            )
        )

    def test_zero_amount(self):
        with self.assertRaises(ValueError):
            validate_transaction(0, "Food", "Expense", date.today())

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            validate_transaction(-100, "Food", "Expense", date.today())

    def test_empty_category(self):
        with self.assertRaises(ValueError):
            validate_transaction(500, "", "Expense", date.today())

    def test_invalid_transaction_type(self):
        with self.assertRaises(ValueError):
            validate_transaction(500, "Food", "Transfer", date.today())

    def test_missing_date(self):
        with self.assertRaises(ValueError):
            validate_transaction(500, "Food", "Expense", None)


class TestTransactionCRUD(unittest.TestCase):

    def setUp(self):
        self.session_patcher = patch("services.Session")
        self.mock_session_class = self.session_patcher.start()

        self.session = MagicMock()
        self.mock_session_class.return_value.__enter__.return_value = self.session

        self.test_date = date(2026, 12, 13)

    def tearDown(self):
        self.session_patcher.stop()

    # CREATE
    def test_add_transaction(self):

        def assign_id(transaction):
            transaction.transaction_id = 1

        self.session.refresh.side_effect = assign_id

        result = add_transaction(
            500,
            "Food",
            "Expense",
            "Lunch",
            self.test_date
        )

        self.assertEqual(result, 1)

        added_transaction = self.session.add.call_args[0][0]

        self.assertEqual(added_transaction.amount, Decimal("500"))
        self.assertEqual(added_transaction.category, "Food")
        self.session.commit.assert_called_once()

    # READ - All transactions
    def test_view_transactions(self):

        sample_data = [
            SimpleNamespace(transaction_id=1, amount=Decimal("500")),
            SimpleNamespace(transaction_id=2, amount=Decimal("1000"))
        ]

        self.session.scalars.return_value.all.return_value = sample_data

        result = view_transactions()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].amount, Decimal("500"))

    # READ - By ID
    def test_get_transaction(self):

        sample_transaction = SimpleNamespace(
            transaction_id=1,
            amount=Decimal("500")
        )

        self.session.get.return_value = sample_transaction

        result = get_transaction(1)

        self.assertEqual(result.transaction_id, 1)
        self.session.get.assert_called_once()

    # UPDATE - Existing transaction
    def test_update_transaction(self):

        sample_transaction = SimpleNamespace(
            amount=Decimal("500"),
            category="Food",
            transaction_type="Expense",
            description="Lunch",
            transaction_date=self.test_date
        )

        self.session.get.return_value = sample_transaction

        result = update_transaction(
            1,
            700,
            "Travel",
            "Expense",
            "Bus ticket",
            self.test_date
        )

        self.assertTrue(result)
        self.assertEqual(sample_transaction.amount, Decimal("700"))
        self.assertEqual(sample_transaction.category, "Travel")
        self.session.commit.assert_called_once()

    # UPDATE - Missing transaction
    def test_update_missing_transaction(self):

        self.session.get.return_value = None

        result = update_transaction(
            99,
            700,
            "Travel",
            "Expense",
            "Bus ticket",
            self.test_date
        )

        self.assertFalse(result)
        self.session.commit.assert_not_called()

    # DELETE - Existing transaction
    def test_delete_transaction(self):

        sample_transaction = SimpleNamespace(transaction_id=1)

        self.session.get.return_value = sample_transaction

        result = delete_transaction(1)

        self.assertTrue(result)
        self.session.delete.assert_called_once_with(sample_transaction)
        self.session.commit.assert_called_once()

    # DELETE - Missing transaction
    def test_delete_missing_transaction(self):

        self.session.get.return_value = None

        result = delete_transaction(99)

        self.assertFalse(result)
        self.session.delete.assert_not_called()
        self.session.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
