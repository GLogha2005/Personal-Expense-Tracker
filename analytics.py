
import pandas as pd
import numpy as np

from services import view_transactions


# =====================================
# 1. Fetch database records
# =====================================

def get_transaction_data():

    transactions = view_transactions()

    data = []

    for t in transactions:

        data.append({
            "transaction_id": t.transaction_id,
            "amount": float(t.amount),
            "category": t.category,
            "transaction_type": t.transaction_type,
            "description": t.description,
            "transaction_date": t.transaction_date
        })

    df = pd.DataFrame(data, columns=[
        "transaction_id",
        "amount",
        "category",
        "transaction_type",
        "description",
        "transaction_date"
    ])

    if not df.empty:
        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"]
        )

    return df


# =====================================
# 2. Calculate total income
# =====================================

def total_income(df):

    income = df.loc[
        df["transaction_type"] == "Income", "amount"
    ].sum()

    return income


# =====================================
# 3. Calculate total expenses
# =====================================

def total_expenses(df):

    expenses = df.loc[
        df["transaction_type"] == "Expense", "amount"
    ].sum()

    return expenses


# =====================================
# 4. Calculate savings
# =====================================

def calculate_savings(df):

    income = total_income(df)
    expenses = total_expenses(df)

    savings = income - expenses

    return savings


# =====================================
# 5. Calculate savings percentage
# =====================================

def savings_percentage(df):

    income = total_income(df)
    savings = calculate_savings(df)

    if income == 0:
        return 0

    percentage = np.divide(savings, income) * 100

    return percentage


# =====================================
# 6. Category-wise expense analysis
# =====================================

def category_analysis(df):

    expenses = df[
        df["transaction_type"] == "Expense"
    ]

    category_data = expenses.groupby(
        "category"
    )["amount"].sum().sort_values(ascending=False)

    return category_data


# =====================================
# 7. Monthly expense analysis
# =====================================

def monthly_analysis(df):

    if df.empty:
        return pd.DataFrame()

    monthly_data = df.copy()

    monthly_data["month"] = (
        monthly_data["transaction_date"].dt.to_period("M")
    )

    monthly_summary = monthly_data.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    return monthly_summary


# =====================================
# 8. Highest expense category
# =====================================

def highest_expense_category(df):

    category_data = category_analysis(df)

    if category_data.empty:
        return "No expenses recorded"

    return category_data.idxmax()


# =====================================
# 9. Complete financial summary
# =====================================

def financial_summary(df):

    summary = {
        "Total Income": total_income(df),
        "Total Expenses": total_expenses(df),
        "Savings": calculate_savings(df),
        "Savings Percentage": savings_percentage(df),
        "Highest Expense Category": highest_expense_category(df)
    }

    return summary
