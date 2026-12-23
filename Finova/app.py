
import streamlit as st
import pandas as pd
import plotly.express as px
from database import create_tables, get_connection

st.set_page_config(
    page_title="Finova | Smart Finance",
    page_icon="💎",
    layout="wide"
)

create_tables()

# Custom Styling
st.markdown("""
<style>
.main {
    background-color: #f7f8fc;
}

.block-container {
    padding-top: 2rem;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #e8eaf0;
    box-shadow: 0 3px 10px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
}

h1 {
    color: #172554;
    font-weight: 800;
}

h2, h3 {
    color: #1e293b;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("💎 FINOVA")
st.sidebar.caption("SMART PERSONAL FINANCE")
st.sidebar.divider()
st.sidebar.success("Your money. Your control.")

# Header
st.title("Welcome to Finova 👋")
st.caption("Your personal financial overview at a glance.")

st.divider()

# Fetch Data
conn = get_connection()

transactions = pd.read_sql_query(
    "SELECT * FROM transactions ORDER BY date DESC",
    conn
)

goals = pd.read_sql_query(
    "SELECT * FROM savings_goals",
    conn
)

conn.close()

# Financial Calculations
if not transactions.empty:
    income = transactions[
        transactions["type"] == "Income"
    ]["amount"].sum()

    expenses = transactions[
        transactions["type"] == "Expense"
    ]["amount"].sum()
else:
    income = 0
    expenses = 0

balance = income - expenses

# Summary Cards
st.subheader("📊 Financial Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Income",
    f"₹{income:,.2f}",
    help="All recorded income"
)

col2.metric(
    "Total Expenses",
    f"₹{expenses:,.2f}",
    help="All recorded expenses"
)

col3.metric(
    "Available Balance",
    f"₹{balance:,.2f}",
    help="Income minus expenses"
)

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("💰 Income vs Expenses")

    if income + expenses > 0:
        chart_data = pd.DataFrame({
            "Type": ["Income", "Expenses"],
            "Amount": [income, expenses]
        })

        fig = px.pie(
            chart_data,
            names="Type",
            values="Amount",
            hole=0.6
        )

        fig.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            legend_title_text=""
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add transactions to view your financial chart.")

with right:
    st.subheader("🎯 Savings Goals")

    if not goals.empty:

        for _, goal in goals.iterrows():

            target = goal["target"]
            saved = goal["saved"]

            progress = min(saved / target, 1)

            st.write(f"**{goal['name']}**")
            st.progress(progress)

            st.caption(
                f"₹{saved:,.0f} saved out of ₹{target:,.0f}"
            )

    else:
        st.info("Create your first savings goal.")

st.divider()

# Recent Transactions
st.subheader("🧾 Recent Transactions")

if not transactions.empty:

    st.dataframe(
        transactions.head(5),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No transactions recorded yet.")

st.divider()

# Financial Insights
st.subheader("💡 Financial Insights")

if income > 0:

    savings_rate = ((income - expenses) / income) * 100

    col1, col2 = st.columns(2)

    col1.metric(
        "Savings Rate",
        f"{savings_rate:.1f}%"
    )

    col2.metric(
        "Expense-to-Income Ratio",
        f"{(expenses / income) * 100:.1f}%"
    )

    if expenses > income:
        st.warning("Your expenses are higher than your income.")
    elif expenses == income:
        st.info("Your income and expenses are equal.")
    else:
        st.success("Your recorded income is higher than your expenses.")

else:
    st.info("Add income transactions to generate financial insights.")

st.divider()

st.caption("FINOVA © 2026 | Smart Money Management")