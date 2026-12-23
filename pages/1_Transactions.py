import streamlit as st
import pandas as pd
from database import get_connection
from datetime import date

st.set_page_config(
    page_title="Transactions | Finova",
    page_icon="💳",
    layout="wide"
)

st.title("💳 Transaction Management")
st.caption("Track, manage and organize your income and expenses.")

st.divider()

# Add Transaction
st.subheader("➕ Add New Transaction")

with st.form("transaction_form"):
    col1, col2 = st.columns(2)

    with col1:
        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        category = st.selectbox(
            "Category",
            [
                "Salary",
                "Business",
                "Food",
                "Shopping",
                "Travel",
                "Education",
                "Bills",
                "Health",
                "Entertainment",
                "Other"
            ]
        )

    with col2:
        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        transaction_date = st.date_input(
            "Date",
            value=date.today()
        )

    description = st.text_input("Description")

    submitted = st.form_submit_button(
        "Add Transaction",
        use_container_width=True
    )

    if submitted:
        if amount <= 0:
            st.error("Please enter an amount greater than zero.")
        else:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO transactions
                (type, category, description, amount, date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                transaction_type,
                category,
                description,
                amount,
                str(transaction_date)
            ))

            conn.commit()
            conn.close()

            st.success("Transaction added successfully!")
            st.rerun()

st.divider()

# Display Transactions
st.subheader("📋 All Transactions")

conn = get_connection()

df = pd.read_sql_query(
    "SELECT * FROM transactions ORDER BY date DESC",
    conn
)

conn.close()

if not df.empty:

    filter_type = st.selectbox(
        "Filter Transactions",
        ["All", "Income", "Expense"]
    )

    if filter_type != "All":
        df = df[df["type"] == filter_type]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.write(f"Total transactions: {len(df)}")

    # Delete Transaction
    st.subheader("🗑️ Delete Transaction")

    transaction_ids = df["id"].tolist()

    if transaction_ids:
        selected_id = st.selectbox(
            "Select Transaction ID",
            transaction_ids
        )

        if st.button("Delete Selected Transaction"):
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM transactions WHERE id = ?",
                (selected_id,)
            )

            conn.commit()
            conn.close()

            st.success("Transaction deleted successfully!")
            st.rerun()

else:
    st.info("No transactions available. Add your first transaction above!")