
import unittest
import pandas as pd

from unittest.mock import patch

from analytics import (
    get_transaction_data,
    total_income,
    total_expenses,
    calculate_savings,
    savings_percentage,
    category_analysis,
    monthly_analysis,
    highest_expense_category,
    financial_summary
)


class TestExpenseAnalytics(unittest.TestCase):

    def setUp(self):

        self.df = pd.DataFrame({
            "transaction_id": [1, 2, 3, 4, 5],
            "amount": [30000, 500, 1000, 2000, 1500],
            "category": [
                "Salary",
                "Food",
                "Travel",
                "Food",
                "Shopping"
            ],
            "transaction_type": [
                "Income",
                "Expense",
                "Expense",
                "Expense",
                "Expense"
            ],
            "description": [
                "Monthly salary",
                "Lunch",
                "Bus ticket",
                "Groceries",
                "Shopping"
            ],
            "transaction_date": pd.to_datetime([
                "2026-12-01",
                "2026-12-02",
                "2026-12-03",
                "2026-12-05",
                "2026-11-15"
            ])
        })

    # 1. Test total income
    def test_total_income(self):

        result = total_income(self.df)

        self.assertEqual(result, 30000)

    # 2. Test total expenses
    def test_total_expenses(self):

        result = total_expenses(self.df)

        self.assertEqual(result, 5000)

    # 3. Test savings
    def test_calculate_savings(self):

        result = calculate_savings(self.df)

        self.assertEqual(result, 25000)

    # 4. Test savings percentage
    def test_savings_percentage(self):

        result = savings_percentage(self.df)

        self.assertAlmostEqual(result, 83.333333, places=5)

    # 5. Test category analysis
    def test_category_analysis(self):

        result = category_analysis(self.df)

        self.assertEqual(result["Food"], 2500)
        self.assertEqual(result["Travel"], 1000)
        self.assertEqual(result["Shopping"], 1500)

    # 6. Test monthly analysis
    def test_monthly_analysis(self):

        result = monthly_analysis(self.df)

        self.assertEqual(result.loc[pd.Period("2026-12"), "Expense"], 3500)
        self.assertEqual(result.loc[pd.Period("2026-12"), "Income"], 30000)

    # 7. Test highest expense category
    def test_highest_expense_category(self):

        result = highest_expense_category(self.df)

        self.assertEqual(result, "Food")

    # 8. Test financial summary
    def test_financial_summary(self):

        result = financial_summary(self.df)

        self.assertEqual(result["Total Income"], 30000)
        self.assertEqual(result["Total Expenses"], 5000)
        self.assertEqual(result["Savings"], 25000)
        self.assertEqual(result["Highest Expense Category"], "Food")

    # 9. Test empty monthly data
    def test_empty_monthly_analysis(self):

        empty_df = self.df.iloc[0:0]

        result = monthly_analysis(empty_df)

        self.assertTrue(result.empty)

    # 10. Test no expense category
    def test_no_expenses(self):

        income_df = self.df[
            self.df["transaction_type"] == "Income"
        ]

        result = highest_expense_category(income_df)

        self.assertEqual(result, "No expenses recorded")

    # 11. Test zero income savings percentage
    def test_zero_income_percentage(self):

        expense_df = self.df[
            self.df["transaction_type"] == "Expense"
        ]

        result = savings_percentage(expense_df)

        self.assertEqual(result, 0)


class TestGetTransactionData(unittest.TestCase):

    @patch("analytics.view_transactions")
    def test_get_transaction_data(self, mock_view):

        mock_transaction = type("Transaction", (), {
            "transaction_id": 1,
            "amount": 500,
            "category": "Food",
            "transaction_type": "Expense",
            "description": "Lunch",
            "transaction_date": pd.Timestamp("2026-12-01").date()
        })()

        mock_view.return_value = [mock_transaction]

        result = get_transaction_data()

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["amount"], 500)
        self.assertEqual(result.iloc[0]["category"], "Food")
        self.assertTrue(
            pd.api.types.is_datetime64_any_dtype(
                result["transaction_date"]
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
