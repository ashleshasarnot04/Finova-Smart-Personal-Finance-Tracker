import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection
from datetime import date

st.set_page_config(
    page_title="Transactions | Finova",
    page_icon="💳",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F6F7FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #202344;
    font-weight: 800;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #ECECF5;
    box-shadow: 0 5px 20px rgba(36,38,83,0.05);
}

.stButton > button, .stFormSubmitButton > button {
    background: linear-gradient(90deg, #7567DC, #9B83ED);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 20px;
}

.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #6255C6;
    color: white;
    border: none;
}

hr {
    border-color: #E8E8F1;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div style="
background: linear-gradient(115deg,#242650,#514A9D,#8172D8);
padding: 32px;
border-radius: 22px;
margin-bottom: 25px;
">
    <p style="color:#DCD9FF;font-size:13px;letter-spacing:2px;">
        FINANCIAL ACTIVITY MANAGEMENT
    </p>
    <h1 style="color:white !important;font-size:34px;margin-bottom:5px;">
        Transactions 💳
    </h1>
    <p style="color:#E4E1FF;font-size:15px;">
        Every transaction tells a story. Keep track of where your money goes.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- FETCH DATA ----------------

def load_transactions():
    conn = get_connection()

    data = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY date DESC, id DESC",
        conn
    )

    conn.close()
    return data


df = load_transactions()


# ---------------- SUMMARY CARDS ----------------

income = df.loc[df["type"] == "Income", "amount"].sum() if not df.empty else 0
expenses = df.loc[df["type"] == "Expense", "amount"].sum() if not df.empty else 0
balance = income - expenses

st.subheader("Transaction Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("💰 Total Income", f"₹{income:,.2f}")

with col2:
    st.metric("💸 Total Expenses", f"₹{expenses:,.2f}")

with col3:
    st.metric("✨ Net Balance", f"₹{balance:,.2f}")

st.write("")
st.divider()


# ---------------- ADD TRANSACTION ----------------

st.subheader("➕ Add New Transaction")
st.caption("Record your income or expenses below.")

with st.form("transaction_form", clear_on_submit=True):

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
            step=100.0,
            format="%.2f"
        )

        transaction_date = st.date_input(
            "Transaction Date",
            value=date.today()
        )

    description = st.text_input(
        "Description",
        placeholder="e.g. Monthly salary, grocery shopping..."
    )

    submitted = st.form_submit_button(
        "＋ Add Transaction",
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


# ---------------- TRANSACTION HISTORY ----------------

st.subheader("📋 Transaction History")
st.caption("View, search and filter all your recorded transactions.")

if not df.empty:

    col1, col2, col3 = st.columns([1, 1, 1.5])

    with col1:
        filter_type = st.selectbox(
            "Transaction Type",
            ["All", "Income", "Expense"]
        )

    with col2:
        categories = ["All"] + sorted(
            df["category"].dropna().unique().tolist()
        )

        filter_category = st.selectbox(
            "Category",
            categories
        )

    with col3:
        search = st.text_input(
            "🔍 Search",
            placeholder="Search description or category..."
        )

    filtered_df = df.copy()

    if filter_type != "All":
        filtered_df = filtered_df[
            filtered_df["type"] == filter_type
        ]

    if filter_category != "All":
        filtered_df = filtered_df[
            filtered_df["category"] == filter_category
        ]

    if search:
        filtered_df = filtered_df[
            filtered_df["description"].fillna("").str.contains(
                search,
                case=False
            ) |
            filtered_df["category"].fillna("").str.contains(
                search,
                case=False
            )
        ]

    display_df = filtered_df.copy()

    display_df["amount"] = display_df["amount"].apply(
        lambda x: f"₹{x:,.2f}"
    )

    display_df = display_df.rename(columns={
        "id": "ID",
        "type": "Type",
        "category": "Category",
        "description": "Description",
        "amount": "Amount",
        "date": "Date"
    })

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} transactions."
    )


    # ---------------- DELETE TRANSACTION ----------------

    st.divider()

    st.subheader("🗑️ Manage Transactions")
    st.caption("Select a transaction if you want to remove it.")

    transaction_ids = filtered_df["id"].tolist()

    if transaction_ids:

        selected_id = st.selectbox(
            "Select Transaction ID to delete",
            transaction_ids
        )

        if st.button("🗑️ Delete Selected Transaction"):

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
        st.info("No transactions match your selected filters.")


    # ---------------- EXPENSE BREAKDOWN ----------------

    st.divider()

    st.subheader("📊 Expense Breakdown")

    expense_df = df[df["type"] == "Expense"]

    if not expense_df.empty:

        category_data = (
            expense_df.groupby("category")["amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="category",
            values="amount",
            hole=0.65,
            color_discrete_sequence=[
                "#7567DC",
                "#F09B9B",
                "#8CC9B5",
                "#F2C879",
                "#8EA8E8",
                "#C49BE8"
            ]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, b=20, l=10, r=10),
            font=dict(
                family="DM Sans",
                color="#34365D"
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Add expense transactions to see your expense breakdown.")

else:
    st.info("No transactions available. Add your first transaction above!")


# ---------------- FOOTER ----------------

st.markdown("""
<br>
<div style="
text-align:center;
padding:20px;
color:#9294AB;
font-size:12px;
">
    💎 FINOVA · SMART PERSONAL FINANCE MANAGEMENT<br>
    Built with Python, Streamlit, SQLite and Plotly
</div>
""", unsafe_allow_html=True)