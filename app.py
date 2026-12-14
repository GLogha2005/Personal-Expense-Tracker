import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date
from sqlalchemy.exc import SQLAlchemyError

from services import (
    add_transaction,
    view_transactions,
    get_transaction,
    update_transaction,
    delete_transaction
)

from analytics import (
    get_transaction_data,
    financial_summary,
    category_analysis
)

from visualization import (
    monthly_income_expense_chart,
    category_expense_chart,
    savings_trend_chart,
    transaction_distribution_chart
)


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

st.markdown("""
<style>

/* Tab container */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

/* Individual tabs */
.stTabs [data-baseweb="tab"] {
    background-color: #1B1F2A;
    border-radius: 8px;
    padding: 10px 20px;
    color: #F1F5F9;
}

/* Selected tab */
.stTabs [aria-selected="true"] {
    background-color: #A78BFA;
    color: white;
}

/* Tab text */
.stTabs [data-baseweb="tab"] p {
    font-weight: 600;
}

/* Buttons */
.stButton > button {
    background-color: #A78BFA;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: 600;
    transition: 0.3s;
}

/* Button hover */
.stButton > button:hover {
    background-color: #8B5CF6;
    color: white;
    border: none;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    border-radius: 8px;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] {
    border-radius: 8px;
}

/* Text areas */
.stTextArea textarea {
    border-radius: 8px;
}

/* ---------- BUTTONS ---------- */

.stButton > button {
    background-color: #A78BFA;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: 600;
    transition: 0.3s;
}

.stButton > button:hover {
    background-color: #8B5CF6;
    color: white;
    border: none;
}

/* ---------- INPUT FIELDS ---------- */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    border-radius: 8px;
}

/* ---------- SELECT BOXES ---------- */

.stSelectbox div[data-baseweb="select"] {
    border-radius: 8px;
}

/* ---------- HEADINGS ---------- */

h1, h2, h3 {
    font-weight: 700;
    letter-spacing: 0.3px;
}

/* ---------- CONTENT SPACING ---------- */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* ---------- ALERT MESSAGES ---------- */

.stAlert {
    border-radius: 10px;
}

/* ---------- DATA TABLES ---------- */

.stDataFrame {
    border-radius: 10px;
}

/* ---------- DIVIDERS ---------- */

hr {
    border-color: #353B4A;
}

</style>
""", unsafe_allow_html=True)

st.title("💰 Personal Expense Tracker")
st.caption("Manage your income, expenses and savings in one place.")


# =========================================
# FETCH DATA
# =========================================

df = get_transaction_data()


# =========================================
# ADVANCED FILTERS
# =========================================

st.sidebar.title("💰 Expense Tracker")
st.sidebar.divider()
st.sidebar.header("🔍 Filters")

if not df.empty:

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )

    # Date Range Filter

    min_date = df["transaction_date"].min().date()
    max_date = df["transaction_date"].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Year Filter

    years = sorted(
        df["transaction_date"].dt.year.unique().tolist(),
        reverse=True
    )

    selected_year = st.sidebar.selectbox(
        "Select Year",
        ["All"] + years
    )

    # Month Filter

    months = [
        "All",
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    selected_month = st.sidebar.selectbox(
        "Select Month",
        months
    )

    # Category Filter

    categories = sorted(
        df["category"].dropna().unique().tolist()
    )

    selected_category = st.sidebar.selectbox(
        "Select Category",
        ["All"] + categories
    )

    # Transaction Type Filter

    selected_type = st.sidebar.selectbox(
        "Transaction Type",
        ["All", "Income", "Expense"]
    )

    # Apply Filters

    filtered_df = df.copy()

    # Date Filtering

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        filtered_df = filtered_df[
            (filtered_df["transaction_date"].dt.date >= start_date) &
            (filtered_df["transaction_date"].dt.date <= end_date)
        ]

    # Year Filtering

    if selected_year != "All":

        filtered_df = filtered_df[
            filtered_df["transaction_date"].dt.year == selected_year
        ]

    # Month Filtering

    if selected_month != "All":

        filtered_df = filtered_df[
            filtered_df["transaction_date"].dt.month_name() == selected_month
        ]

    # Category Filtering

    if selected_category != "All":

        filtered_df = filtered_df[
            filtered_df["category"] == selected_category
        ]

    # Transaction Type Filtering

    if selected_type != "All":

        filtered_df = filtered_df[
            filtered_df["transaction_type"] == selected_type
        ]

else:

    filtered_df = df.copy()

    st.sidebar.info(
        "No transactions available for filtering."
    )


# =========================================
# DASHBOARD TABS
# =========================================

overview, income_tab, expense_tab, transactions_tab, reports_tab = st.tabs(
    [
        "📊 Overview",
        "➕ Add Income",
        "➖ Add Expense",
        "📋 Transactions",
        "📈 Reports"
    ]
)


# =========================================
# TAB 1 - OVERVIEW
# =========================================


with overview:

    st.title("📊 Financial Dashboard")

    st.caption("Track your income, expenses and savings.")

    summary = financial_summary(filtered_df)

    # Financial Metric Cards

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            """
            <div style="
                background-color: #1B1F2A;
                padding: 18px;
                border-radius: 12px;
                border-left: 4px solid #A78BFA;
            ">
                <p style="color: #A1A1AA; margin: 0;">
                    Total Income
                </p>
                <h3 style="color: #A78BFA; margin: 8px 0;">
                    ₹{:,.2f}
                </h3>
            </div>
            """.format(summary["Total Income"]),
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div style="
                background-color: #1B1F2A;
                padding: 18px;
                border-radius: 12px;
                border-left: 4px solid #F87171;
            ">
                <p style="color: #A1A1AA; margin: 0;">
                    Total Expenses
                </p>
                <h3 style="color: #F87171; margin: 8px 0;">
                    ₹{:,.2f}
                </h3>
            </div>
            """.format(summary["Total Expenses"]),
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div style="
                background-color: #1B1F2A;
                padding: 18px;
                border-radius: 12px;
                border-left: 4px solid #34D399;
            ">
                <p style="color: #A1A1AA; margin: 0;">
                    Total Savings
                </p>
                <h3 style="color: #34D399; margin: 8px 0;">
                    ₹{:,.2f}
                </h3>
            </div>
            """.format(summary["Savings"]),
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            """
            <div style="
                background-color: #1B1F2A;
                padding: 18px;
                border-radius: 12px;
                border-left: 4px solid #60A5FA;
            ">
                <p style="color: #A1A1AA; margin: 0;">
                    Savings Rate
                </p>
                <h3 style="color: #60A5FA; margin: 8px 0;">
                    {:.2f}%
                </h3>
            </div>
            """.format(summary["Savings Percentage"]),
            unsafe_allow_html=True
        )

    st.divider()

    # Transaction Summary

    st.subheader("📈 Transaction Summary")

    if not filtered_df.empty:

        summary_chart = (
            filtered_df.groupby("transaction_type")["amount"].sum()
        )

        st.bar_chart(summary_chart)

        # Category-wise Expenses

        st.subheader("📂 Category-wise Expenses")

        category_data = category_analysis(filtered_df)

        if not category_data.empty:

            st.bar_chart(category_data)

        else:

            st.info("No expenses available.")

    else:

        st.info(
            "No transactions found for the selected filters."
        )

    # =====================================
    # FINANCIAL VISUALISATIONS
    # =====================================

    st.divider()

    st.subheader("📊 Financial Visualisations")

    # Monthly Income vs Expenses

    fig1 = monthly_income_expense_chart(filtered_df)

    if fig1 is not None:

        st.pyplot(fig1)
        plt.close(fig1)

    else:

        st.info("No monthly data available.")

    # Category-wise Expenses

    fig2 = category_expense_chart(filtered_df)

    if fig2 is not None:

        st.pyplot(fig2)
        plt.close(fig2)

    else:

        st.info("No expense data available.")

    # Savings Trend

    fig3 = savings_trend_chart(filtered_df)

    if fig3 is not None:

        st.pyplot(fig3)
        plt.close(fig3)

    else:

        st.info("No savings data available.")

    # Transaction Distribution

    fig4 = transaction_distribution_chart(filtered_df)

    if fig4 is not None:

        st.pyplot(fig4)
        plt.close(fig4)

    else:

        st.info("No transaction data available.")


# =========================================
# TAB 2 - ADD INCOME
# =========================================

with income_tab:

    st.subheader("Add New Income")

    with st.form("income_form"):

        amount = st.number_input(
            "Income Amount",
            min_value=0.01,
            step=100.0
        )

        category = st.selectbox(
            "Income Category",
            [
                "Salary",
                "Freelance",
                "Business",
                "Investment",
                "Savings",
                "from_frds/fam"
            ]
        )

        description = st.text_input("Description")

        transaction_date = st.date_input(
            "Transaction Date",
            value=date.today()
        )

        submit_income = st.form_submit_button("Add Income")

        # Correct variable: submit_income

        if submit_income:

            try:

                transaction_id = add_transaction(
                    amount,
                    category,
                    "Income",
                    description,
                    transaction_date
                )

                st.success(
                    f"Income added successfully! ID: {transaction_id}"
                )

                st.rerun()

            except ValueError as e:

                st.error(str(e))

            except SQLAlchemyError:

                st.error(
                    "Database error! Please try again."
                )


# =========================================
# TAB 3 - ADD EXPENSE
# =========================================

with expense_tab:

    st.subheader("Add New Expense")

    with st.form("expense_form"):

        amount = st.number_input(
            "Expense Amount",
            min_value=0.01,
            step=100.0
        )

        category = st.selectbox(
            "Expense Category",
            [
                "Food",
                "Travel",
                "Shopping",
                "online_purchase",
                "Groceries",
                "Entertainment",
                "Health",
                "Education",
                "Other"
            ]
        )

        description = st.text_input("Description")

        transaction_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        submit_expense = st.form_submit_button("Add Expense")

        # Correct variable: submit_expense

        if submit_expense:

            try:

                transaction_id = add_transaction(
                    amount,
                    category,
                    "Expense",
                    description,
                    transaction_date
                )

                st.success(
                    f"Expense added successfully! ID: {transaction_id}"
                )

                st.rerun()

            except ValueError as e:

                st.error(str(e))

            except SQLAlchemyError:

                st.error(
                    "Database error! Please try again."
                )


# =========================================
# TAB 4 - VIEW / UPDATE / DELETE TRANSACTIONS
# =========================================

with transactions_tab:

    st.subheader("All Transactions")

    transaction_df = filtered_df.copy()

    if transaction_df.empty:

        st.info("No transactions available.")

    else:

        st.dataframe(
            transaction_df,
            use_container_width=True
        )

        st.divider()

        st.subheader("Update or Delete Transaction")

        transaction_ids = transaction_df[
            "transaction_id"
        ].tolist()

        selected_id = st.selectbox(
            "Select Transaction ID",
            transaction_ids
        )

        transaction = get_transaction(selected_id)

        if transaction:

            # =================================
            # UPDATE TRANSACTION FORM
            # =================================

            with st.form("update_transaction_form"):

                amount = st.number_input(
                    "Amount",
                    min_value=0.01,
                    value=float(transaction.amount),
                    step=100.0
                )

                transaction_type = st.selectbox(
                    "Transaction Type",
                    ["Income", "Expense"],
                    index=["Income", "Expense"].index(
                        transaction.transaction_type
                    )
                )

                category = st.text_input(
                    "Category",
                    value=transaction.category
                )

                description = st.text_input(
                    "Description",
                    value=transaction.description or ""
                )

                transaction_date = st.date_input(
                    "Date",
                    value=transaction.transaction_date
                )

                update_button = st.form_submit_button(
                    "Update Transaction"
                )

                if update_button:

                    try:

                        result = update_transaction(
                            selected_id,
                            amount,
                            category,
                            transaction_type,
                            description,
                            transaction_date
                        )

                        if result:

                            st.success(
                                "Transaction updated successfully!"
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "Transaction not found."
                            )

                    except ValueError as e:

                        st.error(str(e))

                    except SQLAlchemyError:

                        st.error(
                            "Unable to update transaction."
                        )

            # =================================
            # DELETE TRANSACTION
            # Outside the update form
            # =================================

            st.divider()

            if st.button("Delete Selected Transaction"):

                try:

                    result = delete_transaction(selected_id)

                    if result:

                        st.success(
                            "Transaction deleted successfully!"
                        )

                        st.rerun()

                    else:

                        st.warning(
                            "Transaction not found."
                        )

                except SQLAlchemyError:

                    st.error(
                        "Unable to delete transaction."
                    )


# =========================================
# TAB 5 - REPORTS
# =========================================

with reports_tab:

    st.subheader("Financial Reports")

    st.write("Selected Filter Results")

    report = financial_summary(filtered_df)

    for key, value in report.items():

        if isinstance(value, (int, float)):

            st.write(f"**{key}:** {value:,.2f}")

        else:

            st.write(f"**{key}:** {value}")

    st.divider()

    # =====================================
    # MONTHLY TRANSACTION REPORT
    # =====================================

    st.subheader("Monthly Transactions")

    if not filtered_df.empty:

        monthly_df = filtered_df.copy()

        monthly_df["Month"] = (
            monthly_df["transaction_date"].dt.strftime("%Y-%m")
        )

        monthly_report = monthly_df.pivot_table(
            index="Month",
            columns="transaction_type",
            values="amount",
            aggfunc="sum",
            fill_value=0
        )

        st.dataframe(
            monthly_report,
            use_container_width=True
        )

    else:

        st.info("No data available for the report.")

    # =====================================
    # CSV DOWNLOADS
    # =====================================

    st.divider()

    st.subheader("📥 Download Financial Reports")

    # Download All Transactions

    if not df.empty:

        csv_data = df.to_csv(index=False)

        st.download_button(
            label="Download All Transactions",
            data=csv_data,
            file_name="all_transactions.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No transactions available to download."
        )

    st.divider()

    # Download Filtered Transactions

    st.subheader("Download Filtered Transactions")

    if not filtered_df.empty:

        filtered_csv = filtered_df.to_csv(index=False)

        st.download_button(
            label="Download Filtered Data",
            data=filtered_csv,
            file_name="filtered_transactions.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "No filtered transactions available."
        )

    st.divider()

    # Download Monthly Summary

    st.subheader("Download Monthly Summary")

    if not df.empty:

        monthly_df = df.copy()

        monthly_df["transaction_date"] = pd.to_datetime(
            monthly_df["transaction_date"]
        )

        monthly_df["Month"] = (
            monthly_df["transaction_date"].dt.to_period("M")
        )

        monthly_summary = monthly_df.pivot_table(
            index="Month",
            columns="transaction_type",
            values="amount",
            aggfunc="sum",
            fill_value=0
        )

        monthly_summary = monthly_summary.reindex(
            columns=["Income", "Expense"],
            fill_value=0
        )

        monthly_summary["Savings"] = (
            monthly_summary["Income"] -
            monthly_summary["Expense"]
        )

        monthly_summary = monthly_summary.reset_index()

        st.dataframe(
            monthly_summary,
            use_container_width=True
        )

        monthly_csv = monthly_summary.to_csv(index=False)

        st.download_button(
            label="Download Monthly Summary",
            data=monthly_csv,
            file_name="monthly_financial_summary.csv",
            mime="text/csv"
        )

    else:

        st.info("No monthly data available.")
