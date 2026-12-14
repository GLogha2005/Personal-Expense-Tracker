
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# Common dark theme styling for all charts

def apply_dark_theme(fig, ax, title):

    fig.patch.set_facecolor("#1B1F2A")
    ax.set_facecolor("#1B1F2A")

    ax.set_title(
        title,
        color="#F1F5F9",
        fontsize=14,
        fontweight="bold",
        pad=18
    )

    ax.tick_params(colors="#CBD5E1")

    ax.xaxis.label.set_color("#CBD5E1")
    ax.yaxis.label.set_color("#CBD5E1")

    for spine in ax.spines.values():
        spine.set_color("#475569")

    ax.grid(
        True,
        linestyle="--",
        alpha=0.2,
        color="#94A3B8"
    )

    ax.set_axisbelow(True)


# 1. Monthly Income vs Expenses

def monthly_income_expense_chart(df):

    if df.empty:
        return None

    data = df.copy()

    data["month"] = (
        data["transaction_date"].dt.to_period("M")
    )

    monthly_data = data.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    monthly_data = monthly_data.reindex(
        columns=["Income", "Expense"],
        fill_value=0
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    monthly_data.plot(
        kind="bar",
        ax=ax,
        width=0.7,
        color=["#34D399", "#F87171"]
    )

    apply_dark_theme(
        fig,
        ax,
        "Monthly Income vs Expenses"
    )

    ax.set_xlabel("Month")
    ax.set_ylabel("Amount (₹)")

    ax.legend(
        title="Transaction Type",
        facecolor="#1B1F2A",
        edgecolor="#475569",
        labelcolor="#F1F5F9",
        title_fontsize=10
    )

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    return fig


# 2. Category-wise Expenses

def category_expense_chart(df):

    if df.empty:
        return None

    expenses = df[
        df["transaction_type"] == "Expense"
    ]

    if expenses.empty:
        return None

    category_data = expenses.groupby(
        "category"
    )["amount"].sum()

    fig, ax = plt.subplots(figsize=(8, 6))

    fig.patch.set_facecolor("#1B1F2A")
    ax.set_facecolor("#1B1F2A")

    ax.pie(
        category_data,
        labels=category_data.index,
        autopct="%1.1f%%",
        startangle=90,
        textprops={"color": "#F1F5F9"},
        wedgeprops={
            "edgecolor": "#1B1F2A",
            "linewidth": 2
        }
    )

    ax.set_title(
        "Category-wise Expenses",
        color="#F1F5F9",
        fontsize=14,
        fontweight="bold",
        pad=18
    )

    plt.tight_layout()

    return fig


# 3. Monthly Savings Trend

def savings_trend_chart(df):

    if df.empty:
        return None

    data = df.copy()

    data["month"] = (
        data["transaction_date"].dt.to_period("M")
    )

    monthly_data = data.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    monthly_data = monthly_data.reindex(
        columns=["Income", "Expense"],
        fill_value=0
    )

    monthly_data["Savings"] = (
        monthly_data["Income"] -
        monthly_data["Expense"]
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        monthly_data.index.astype(str),
        monthly_data["Savings"],
        marker="o",
        linewidth=2.5,
        markersize=7,
        color="#A78BFA",
        markerfacecolor="#C4B5FD"
    )

    apply_dark_theme(
        fig,
        ax,
        "Monthly Savings Trend"
    )

    ax.set_xlabel("Month")
    ax.set_ylabel("Savings (₹)")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    return fig


# 4. Transaction Distribution

def transaction_distribution_chart(df):

    if df.empty:
        return None

    transaction_count = (
        df["transaction_type"].value_counts()
    )

    fig, ax = plt.subplots(figsize=(7, 5))

    transaction_count.plot(
        kind="bar",
        ax=ax,
        color=["#A78BFA", "#60A5FA"],
        width=0.6
    )

    apply_dark_theme(
        fig,
        ax,
        "Transaction Distribution"
    )

    ax.set_xlabel("Transaction Type")
    ax.set_ylabel("Number of Transactions")

    plt.xticks(rotation=0)

    plt.tight_layout()

    return fig
