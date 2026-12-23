
import streamlit as st
import pandas as pd
import plotly.express as px
from database import create_tables, get_connection

st.set_page_config(
    page_title="Finova | Smart Finance",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

create_tables()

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
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #171B3A 0%, #252653 100%);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15);
}

/* Main headings */

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #202344;
    font-weight: 800;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background: white;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #ECECF5;
    box-shadow: 0 5px 20px rgba(36,38,83,0.05);
    transition: 0.25s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: #A99AF5;
    transform: translateY(-3px);
}

div[data-testid="stMetricLabel"] {
    color: #777B98;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #252653;
    font-weight: 800;
}

/* Buttons */

.stButton > button {
    background: linear-gradient(90deg, #7567DC, #9B83ED);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 22px;
}

.stButton > button:hover {
    border: none;
    color: white;
    background: #6255C6;
}

/* Progress */

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #7567DC, #B29CF5);
}

/* Dataframe */

div[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}

/* Divider */

hr {
    border-color: #E8E8F1;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("""
<div style="padding: 15px 5px 25px 5px;">
    <h1 style="color:#FFFFFF !important; font-size:32px;">
        💎 FINOVA
    </h1>
    <p style="color:#BDBFEA !important; font-size:12px; letter-spacing:2px;">
        SMART FINANCE MANAGEMENT
    </p>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.markdown("""
<div style="background:rgba(255,255,255,0.09);
padding:18px;border-radius:14px;">
    <p style="font-size:14px;color:#C9C8F0 !important;">
        YOUR FINANCIAL SPACE
    </p>
    <h3 style="color:white !important;font-size:19px;">
        Your money.<br>Your control.
    </h3>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.caption("Navigate using the pages above.")


# ---------------- HEADER ----------------

st.markdown("""
<div style="
background:linear-gradient(115deg,#242650,#514A9D,#8172D8);
padding:32px;
border-radius:22px;
margin-bottom:25px;
">
    <p style="color:#DCD9FF;font-size:13px;letter-spacing:2px;">
        YOUR PERSONAL FINANCE DASHBOARD
    </p>
    <h1 style="color:white !important;font-size:34px;margin-bottom:5px;">
        Welcome to Finova ✨
    </h1>
    <p style="color:#E4E1FF;font-size:15px;">
        Take control of your money and make smarter financial decisions.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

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


# ---------------- CALCULATIONS ----------------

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


# ---------------- SUMMARY ----------------

st.subheader("Financial Overview")

st.caption("A quick snapshot of your financial activity.")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Income",
        f"₹{income:,.2f}"
    )

with col2:
    st.metric(
        "💸 Total Expenses",
        f"₹{expenses:,.2f}"
    )

with col3:
    st.metric(
        "✨ Available Balance",
        f"₹{balance:,.2f}"
    )

st.write("")


# ---------------- CHARTS ----------------

left, right = st.columns([1.1, 1])

with left:

    st.subheader("Income & Expenses")

    if income + expenses > 0:

        chart_data = pd.DataFrame({
            "Type": ["Income", "Expenses"],
            "Amount": [income, expenses]
        })

        fig = px.pie(
            chart_data,
            names="Type",
            values="Amount",
            hole=0.68,
            color="Type",
            color_discrete_map={
                "Income": "#7567DC",
                "Expenses": "#F09B9B"
            }
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=25,b=15,l=15,r=15),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.1,
                xanchor="center",
                x=0.5
            ),
            font=dict(family="DM Sans",color="#34365D")
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Add transactions to view your financial overview.")


with right:

    st.subheader("Savings Goals")

    if not goals.empty:

        for _, goal in goals.iterrows():

            target = goal["target"]
            saved = goal["saved"]

            progress = min(saved / target, 1) if target > 0 else 0

            st.markdown(f"**🎯 {goal['name']}**")

            st.progress(progress)

            st.caption(
                f"₹{saved:,.0f} saved of ₹{target:,.0f} · {progress*100:.1f}%"
            )

            st.write("")

    else:
        st.info("Create your first savings goal to see progress here.")


st.divider()


# ---------------- RECENT TRANSACTIONS ----------------

st.subheader("Recent Transactions")

if not transactions.empty:

    recent = transactions.head(5).copy()

    recent["amount"] = recent["amount"].apply(
        lambda x: f"₹{x:,.2f}"
    )

    st.dataframe(
        recent,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Your transactions will appear here.")


st.divider()


# ---------------- FINANCIAL INSIGHTS ----------------

st.subheader("Financial Insights")

if income > 0:

    savings_rate = ((income - expenses) / income) * 100
    expense_ratio = (expenses / income) * 100

    col1, col2 = st.columns(2)

    col1.metric(
        "Savings Rate",
        f"{savings_rate:.1f}%"
    )

    col2.metric(
        "Expense-to-Income Ratio",
        f"{expense_ratio:.1f}%"
    )

    if expenses > income:
        st.warning("Your expenses are currently higher than your income.")

    elif expenses == income:
        st.info("Your income and expenses are currently equal.")

    else:
        st.success("Your recorded income is higher than your expenses. Keep tracking!")

else:

    st.info("Add income transactions to generate financial insights.")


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