import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection

st.set_page_config(
    page_title="Analytics | Finova",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Financial Analytics")
st.caption("Understand your spending patterns and financial performance.")

st.divider()

# Fetch transactions
conn = get_connection()

df = pd.read_sql_query(
    "SELECT * FROM transactions",
    conn
)

conn.close()

if not df.empty:

    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")

    # Summary
    income = df[df["type"] == "Income"]["amount"].sum()
    expenses = df[df["type"] == "Expense"]["amount"].sum()
    balance = income - expenses

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Income", f"₹{income:,.2f}")
    col2.metric("Total Expenses", f"₹{expenses:,.2f}")
    col3.metric("Net Balance", f"₹{balance:,.2f}")

    st.divider()

    # Income vs Expenses
    st.subheader("💰 Income vs Expenses")

    summary = df.groupby("type")["amount"].sum().reset_index()

    fig1 = px.bar(
        summary,
        x="type",
        y="amount",
        color="type",
        text_auto=".2s",
        title="Income and Expense Comparison"
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.divider()

    # Category-wise Expenses
    st.subheader("🛍️ Spending by Category")

    expense_df = df[df["type"] == "Expense"]

    if not expense_df.empty:

        category_summary = (
            expense_df.groupby("category")["amount"]
            .sum()
            .reset_index()
        )

        fig2 = px.pie(
            category_summary,
            names="category",
            values="amount",
            hole=0.5,
            title="Expense Distribution"
        )

        st.plotly_chart(fig2, use_container_width=True)

    else:
        st.info("No expense transactions available yet.")

    st.divider()

    # Monthly Trends
    st.subheader("📅 Monthly Financial Trends")

    monthly = (
        df.groupby(["month", "type"])["amount"]
        .sum()
        .reset_index()
    )

    fig3 = px.line(
        monthly,
        x="month",
        y="amount",
        color="type",
        markers=True,
        title="Monthly Income and Expense Trends"
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.divider()

    # Download Report
    st.subheader("📥 Download Financial Report")

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Transactions CSV",
        data=csv,
        file_name="finova_financial_report.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info(
        "No transaction data available. "
        "Add income and expenses to see your financial analytics."
    )