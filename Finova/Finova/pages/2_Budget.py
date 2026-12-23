import streamlit as st
import pandas as pd
from database import get_connection
from datetime import date

st.set_page_config(
    page_title="Budget Manager | Finova",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Budget Manager")
st.caption("Plan your spending and stay within your monthly limits.")

st.divider()

# Current month
current_month = date.today().strftime("%Y-%m")

# Add Budget
st.subheader("➕ Set Monthly Budget")

with st.form("budget_form"):
    category = st.selectbox(
        "Select Category",
        ["Food", "Shopping", "Travel", "Education",
         "Bills", "Health", "Entertainment", "Other"]
    )

    amount = st.number_input(
        "Monthly Budget (₹)",
        min_value=1.0,
        step=100.0
    )

    submitted = st.form_submit_button(
        "Save Budget",
        use_container_width=True
    )

    if submitted:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id FROM budgets
            WHERE category = ? AND month = ?
        """, (category, current_month))

        existing = cursor.fetchone()

        if existing:
            cursor.execute("""
                UPDATE budgets
                SET amount = ?
                WHERE id = ?
            """, (amount, existing[0]))
        else:
            cursor.execute("""
                INSERT INTO budgets (category, amount, month)
                VALUES (?, ?, ?)
            """, (category, amount, current_month))

        conn.commit()
        conn.close()

        st.success("Budget saved successfully!")
        st.rerun()

st.divider()

# Budget Overview
st.subheader("📈 Monthly Budget Overview")

conn = get_connection()

budgets = pd.read_sql_query(
    "SELECT * FROM budgets WHERE month = ?",
    conn,
    params=(current_month,)
)

expenses = pd.read_sql_query(
    """
    SELECT category, SUM(amount) AS spent
    FROM transactions
    WHERE type = 'Expense' AND date LIKE ?
    GROUP BY category
    """,
    conn,
    params=(current_month + "%",)
)

conn.close()

if not budgets.empty:

    for _, budget in budgets.iterrows():

        category = budget["category"]
        limit = budget["amount"]

        spent_row = expenses[
            expenses["category"] == category
        ]

        spent = (
            spent_row["spent"].iloc[0]
            if not spent_row.empty else 0
        )

        remaining = limit - spent

        st.markdown(f"### {category}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Budget", f"₹{limit:,.2f}")
        col2.metric("Spent", f"₹{spent:,.2f}")
        col3.metric("Remaining", f"₹{remaining:,.2f}")

        progress = min(spent / limit, 1.0)

        st.progress(progress)

        if spent > limit:
            st.error("Budget exceeded!")
        elif spent >= limit * 0.8:
            st.warning("You have used 80% or more of your budget.")
        else:
            st.success("You are within your budget.")

        st.divider()

else:
    st.info("No budgets set for this month. Add your first budget above!")