import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection
from datetime import date

st.set_page_config(
    page_title="Budget Manager | Finova",
    page_icon="📊",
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

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #7567DC, #9B83ED);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 20px;
}

hr {
    border-color: #E8E8F1;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

current_month = date.today().strftime("%Y-%m")
month_name = date.today().strftime("%B %Y")

st.markdown(f"""
<div style="
background: linear-gradient(115deg,#242650,#514A9D,#8172D8);
padding: 32px;
border-radius: 22px;
margin-bottom: 25px;
">
    <p style="color:#DCD9FF;font-size:13px;letter-spacing:2px;">
        SMART FINANCIAL PLANNING
    </p>

    <h1 style="color:white !important;font-size:34px;margin-bottom:5px;">
        Budget Manager 📊
    </h1>

    <p style="color:#E4E1FF;font-size:15px;">
        Take control of your spending and make every rupee count.
    </p>

    <p style="color:#DCD9FF;font-size:13px;">
        {month_name}
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- ADD / UPDATE BUDGET ----------------

st.subheader("➕ Set Your Monthly Budget")

st.caption("Create a spending limit for each category.")

with st.form("budget_form", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:
        category = st.selectbox(
            "Select Category",
            [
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
            "Monthly Budget (₹)",
            min_value=1.0,
            step=100.0,
            format="%.2f"
        )

    submitted = st.form_submit_button(
        "＋ Save Monthly Budget",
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

        st.success(f"{category} budget saved successfully!")
        st.rerun()


st.divider()


# ---------------- FETCH BUDGET DATA ----------------

conn = get_connection()

budgets = pd.read_sql_query(
    """
    SELECT * FROM budgets
    WHERE month = ?
    ORDER BY category
    """,
    conn,
    params=(current_month,)
)

expenses = pd.read_sql_query(
    """
    SELECT category, SUM(amount) AS spent
    FROM transactions
    WHERE type = 'Expense'
    AND date LIKE ?
    GROUP BY category
    """,
    conn,
    params=(current_month + "%",)
)

conn.close()


# ---------------- BUDGET CALCULATIONS ----------------

if not budgets.empty:

    budget_data = budgets.copy()

    budget_data = budget_data.merge(
        expenses,
        on="category",
        how="left"
    )

    budget_data["spent"] = budget_data["spent"].fillna(0)

    budget_data["remaining"] = (
        budget_data["amount"] - budget_data["spent"]
    )

    budget_data["usage"] = (
        budget_data["spent"] / budget_data["amount"] * 100
    )

    total_budget = budget_data["amount"].sum()
    total_spent = budget_data["spent"].sum()
    total_remaining = total_budget - total_spent

    usage_percentage = (
        total_spent / total_budget * 100
        if total_budget > 0 else 0
    )


    # ---------------- SUMMARY CARDS ----------------

    st.subheader("📈 Monthly Budget Overview")

    st.caption("Your financial snapshot for this month.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "💰 Total Budget",
            f"₹{total_budget:,.2f}"
        )

    with col2:
        st.metric(
            "💸 Total Spent",
            f"₹{total_spent:,.2f}",
            delta=f"{usage_percentage:.1f}% used",
            delta_color="inverse"
        )

    with col3:
        st.metric(
            "✨ Remaining Budget",
            f"₹{total_remaining:,.2f}",
            delta="Available balance" if total_remaining >= 0 else "Over budget",
            delta_color="normal" if total_remaining >= 0 else "inverse"
        )

    st.write("")

    st.markdown("### Overall Budget Utilisation")

    st.progress(min(max(usage_percentage / 100, 0.0), 1.0))

    st.caption(
        f"You have used {usage_percentage:.1f}% of your total monthly budget."
    )

    if total_spent > total_budget:
        st.error("⚠️ Your overall spending has exceeded your monthly budget.")

    elif usage_percentage >= 80:
        st.warning("⚠️ You have used 80% or more of your total budget.")

    else:
        st.success("🎉 Great! Your overall spending is within budget.")


    st.divider()


    # ---------------- CATEGORY-WISE TRACKING ----------------

    st.subheader("📊 Category-wise Budget Tracking")

    st.caption(
        "Monitor how much you spend in each category."
    )

    for _, row in budget_data.iterrows():

        category_name = row["category"]
        limit = row["amount"]
        spent = row["spent"]
        remaining = row["remaining"]
        usage = row["usage"]

        st.markdown(f"### {category_name}")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Budget Limit",
            f"₹{limit:,.2f}"
        )

        col2.metric(
            "Amount Spent",
            f"₹{spent:,.2f}"
        )

        col3.metric(
            "Remaining",
            f"₹{remaining:,.2f}"
        )

        progress = min(max(spent / limit, 0.0), 1.0)

        st.progress(progress)

        st.caption(f"{usage:.1f}% of budget used")

        if spent > limit:

            st.error(
                f"🚨 Budget exceeded by ₹{abs(remaining):,.2f}!"
            )

        elif usage >= 80:

            st.warning(
                "⚠️ Careful! You have used 80% or more of this budget."
            )

        else:

            st.success(
                "✓ You are within your budget."
            )

        st.write("")


    st.divider()


    # ---------------- BUDGET DISTRIBUTION CHART ----------------

    st.subheader("🍩 Budget Distribution")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        fig = px.pie(
            budget_data,
            names="category",
            values="amount",
            hole=0.65,
            color_discrete_sequence=[
                "#7567DC",
                "#F09B9B",
                "#8CC9B5",
                "#F2C879",
                "#8EA8E8",
                "#C49BE8",
                "#E7A6C9",
                "#A5B4FC"
            ]
        )

        fig.update_layout(
            title="Budget Allocation",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="DM Sans",
                color="#34365D"
            ),
            margin=dict(t=50, b=20, l=10, r=10)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    with chart_col2:

        fig2 = px.bar(
            budget_data,
            x="category",
            y=["amount", "spent"],
            barmode="group",
            title="Budget vs Actual Spending",
            color_discrete_sequence=[
                "#7567DC",
                "#F09B9B"
            ]
        )

        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="DM Sans",
                color="#34365D"
            ),
            xaxis_title="Category",
            yaxis_title="Amount (₹)",
            legend_title="",
            margin=dict(t=50, b=20, l=10, r=10)
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )


    st.divider()


    # ---------------- BUDGET TABLE ----------------

    st.subheader("📋 Budget Summary")

    display_df = budget_data[
        ["category", "amount", "spent", "remaining", "usage"]
    ].copy()

    display_df = display_df.rename(columns={
        "category": "Category",
        "amount": "Budget (₹)",
        "spent": "Spent (₹)",
        "remaining": "Remaining (₹)",
        "usage": "Usage (%)"
    })

    display_df["Usage (%)"] = display_df["Usage (%)"].round(1)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No budgets set for this month. Add your first budget above to get started!"
    )

    st.markdown("""
    <div style="
        background:white;
        padding:30px;
        border-radius:18px;
        border:1px solid #ECECF5;
        text-align:center;
    ">
        <h2 style="color:#7567DC;">💜 Start Planning Your Money</h2>
        <p style="color:#777990;">
            Create monthly category budgets and track your spending with Finova.
        </p>
    </div>
    """, unsafe_allow_html=True)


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