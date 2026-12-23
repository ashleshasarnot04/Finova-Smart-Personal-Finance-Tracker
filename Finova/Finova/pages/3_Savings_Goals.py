import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(
    page_title="Savings Goals | Finova",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 Savings Goals")
st.caption("Set financial goals and track your savings journey.")

st.divider()

# Create Goal
st.subheader("➕ Create a Savings Goal")

with st.form("goal_form"):
    goal_name = st.text_input(
        "Goal Name",
        placeholder="Example: New Laptop"
    )

    target = st.number_input(
        "Target Amount (₹)",
        min_value=1.0,
        step=500.0
    )

    submitted = st.form_submit_button(
        "Create Goal",
        use_container_width=True
    )

    if submitted:
        if not goal_name.strip():
            st.error("Please enter a goal name.")
        else:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO savings_goals (name, target, saved)
                VALUES (?, ?, 0)
            """, (goal_name.strip(), target))

            conn.commit()
            conn.close()

            st.success("Savings goal created successfully!")
            st.rerun()

st.divider()

# Display Goals
st.subheader("📈 Your Savings Progress")

conn = get_connection()

goals = pd.read_sql_query(
    "SELECT * FROM savings_goals ORDER BY id DESC",
    conn
)

conn.close()

if not goals.empty:

    for _, goal in goals.iterrows():

        st.markdown(f"### 🎯 {goal['name']}")

        target_amount = goal["target"]
        saved_amount = goal["saved"]

        progress = min(saved_amount / target_amount, 1.0)
        remaining = max(target_amount - saved_amount, 0)

        col1, col2, col3 = st.columns(3)

        col1.metric("Target", f"₹{target_amount:,.2f}")
        col2.metric("Saved", f"₹{saved_amount:,.2f}")
        col3.metric("Remaining", f"₹{remaining:,.2f}")

        st.progress(progress)
        st.caption(f"{progress * 100:.1f}% completed")

        if progress >= 1:
            st.success("Congratulations! Your goal is completed.")

        st.divider()

    # Update Savings
    st.subheader("💰 Update Your Savings")

    goal_options = {
        f"{row['name']} (ID: {row['id']})": row["id"]
        for _, row in goals.iterrows()
    }

    selected_goal = st.selectbox(
        "Select Goal",
        list(goal_options.keys())
    )

    selected_id = goal_options[selected_goal]

    selected_row = goals[goals["id"] == selected_id].iloc[0]

    remaining_amount = max(
        selected_row["target"] - selected_row["saved"], 0
    )

    if remaining_amount > 0:
        saving_amount = st.number_input(
            "Amount to Add (₹)",
            min_value=1.0,
            max_value=float(remaining_amount),
            step=100.0,
            key="saving_amount"
        )

        if st.button("Update Savings"):
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE savings_goals
                SET saved = saved + ?
                WHERE id = ?
            """, (saving_amount, selected_id))

            conn.commit()
            conn.close()

            st.success("Savings updated successfully!")
            st.rerun()
    else:
        st.success("This goal is already completed!")

    # Delete Goal
    st.subheader("🗑️ Delete a Goal")

    if st.button("Delete Selected Goal"):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM savings_goals WHERE id = ?",
            (selected_id,)
        )

        conn.commit()
        conn.close()

        st.success("Goal deleted successfully!")
        st.rerun()

else:
    st.info("No savings goals yet. Create your first goal above!")