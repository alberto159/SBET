
import streamlit as st
import pandas as pd
from datetime import date

# ==================================
# PAGE SETTINGS
# ==================================

st.set_page_config(
    page_title="Student Budget",
    page_icon="💰",
    layout="centered"
)

# ==================================
# DARK BLUE DESIGN
# ==================================

st.markdown("""
<style>
.stApp {
    background: #0e1626;
    color: #e8eef9;
}

.block-container {
    max-width: 650px;
    padding-top: 2rem;
}

[data-testid="stMetric"] {
    background: #17233a;
    border: 1px solid #2a3a58;
    padding: 15px;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #e8eef9;
}

h1, h2, h3, p, label {
    color: #e8eef9 !important;
}

.stButton button {
    background: #4d94f5;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stButton button:hover {
    background: #2674dc;
    color: white;
}

section[data-testid="stVerticalBlock"] > div {
    gap: 0.8rem;
}
</style>
""", unsafe_allow_html=True)

# ==================================
# SESSION STATE
# ==================================

if "expenses" not in st.session_state:
    st.session_state.expenses = []

if "budget" not in st.session_state:
    st.session_state.budget = 0.0

# ==================================
# FUNCTIONS
# ==================================

def peso(amount):
    return f"₱{amount:,.2f}"


def get_monthly_expenses():
    current_month = date.today().strftime("%Y-%m")

    return [
        expense
        for expense in st.session_state.expenses
        if expense["Date"].startswith(current_month)
    ]


def calculate_total(records):
    total = 0

    for expense in records:
        total += expense["Amount"]

    return total


def calculate_balance(budget, spent):
    return budget - spent


def category_totals(records):
    if not records:
        return pd.DataFrame(
            columns=["Category", "Amount"]
        )

    df = pd.DataFrame(records)

    return (
        df.groupby("Category")["Amount"]
        .sum()
        .reset_index()
        .sort_values("Amount", ascending=False)
    )


# ==================================
# HEADER
# ==================================

col1, col2 = st.columns([3, 1])

with col1:
    st.title("Student budget")

with col2:
    if st.button("Clear all data"):
        st.session_state.expenses = []
        st.session_state.budget = 0.0
        st.rerun()

# ==================================
# MONTHLY BUDGET CARD
# ==================================

st.markdown("### 💰 Monthly Budget")

budget = st.number_input(
    "Monthly budget (₱)",
    min_value=0.0,
    step=100.0,
    value=float(st.session_state.budget)
)

st.session_state.budget = budget

# ==================================
# CALCULATIONS
# ==================================

monthly = get_monthly_expenses()

spent = calculate_total(monthly)

remaining = calculate_balance(
    budget,
    spent
)

percentage = (
    spent / budget
    if budget > 0
    else 0
)

# ==================================
# BALANCE DISPLAY
# ==================================

st.caption("Left to spend this month")

st.markdown(
    f"<h1 style='font-size:45px;color:#e8eef9;'>"
    f"{peso(remaining)}</h1>",
    unsafe_allow_html=True
)

st.progress(min(percentage, 1.0))

if budget > 0:

    st.caption(
        f"You've spent {peso(spent)} of "
        f"{peso(budget)} ({percentage * 100:.0f}%)."
    )

    if remaining < 0:
        st.error("You exceeded your monthly budget!")

    elif percentage >= 0.80:
        st.warning("You're getting close to your budget limit!")

    else:
        st.success("Your spending is within your budget.")

else:
    st.info("Set your monthly budget to start.")

# ==================================
# SUMMARY METRICS
# ==================================

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Expenses", peso(spent))

with col2:
    st.metric("Remaining Balance", peso(remaining))

st.divider()

# ==================================
# ADD EXPENSE
# ==================================

st.subheader("➕ Add an expense")

with st.form("expense_form", clear_on_submit=True):

    amount = st.number_input(
        "Amount (₱)",
        min_value=0.0,
        step=10.0
    )

    category = st.selectbox(
        "Category",
        [
            "Food",
            "Rent",
            "Transportation",
            "Books & Supplies",
            "Tuition & Fees",
            "Social",
            "Health",
            "Load & Internet",
            "Other"
        ]
    )

    note = st.text_input(
        "Note",
        placeholder="Lunch at the canteen"
    )

    expense_date = st.date_input(
        "Date",
        value=date.today()
    )

    add_expense = st.form_submit_button(
        "Add expense",
        use_container_width=True
    )

    if add_expense:

        if amount <= 0:
            st.error("Enter an amount greater than zero.")

        elif not note.strip():
            st.error("Please enter an expense description.")

        else:

            new_expense = {
                "Amount": round(amount, 2),
                "Category": category,
                "Note": note.strip(),
                "Date": str(expense_date)
            }

            st.session_state.expenses.append(
                new_expense
            )

            st.success("Expense successfully added!")

            st.rerun()

st.divider()

# ==================================
# CATEGORY BREAKDOWN
# ==================================

st.subheader("📊 Where your money goes")

summary = category_totals(monthly)

if not summary.empty:

    st.bar_chart(
        summary.set_index("Category"),
        color="#4d94f5"
    )

    for _, row in summary.iterrows():

        st.write(
            f"**{row['Category']}** — {peso(row['Amount'])}"
        )

else:
    st.info("No expenses this month yet.")

st.divider()

# ==================================
# RECENT EXPENSES
# ==================================

st.subheader("🧾 Recent expenses")

if st.session_state.expenses:

    recent = sorted(
        st.session_state.expenses,
        key=lambda x: x["Date"],
        reverse=True
    )

    for i, expense in enumerate(recent[:20]):

        col1, col2 = st.columns([3, 1])

        with col1:

            st.write(f"**{expense['Note']}**")

            st.caption(
                f"{expense['Category']} • {expense['Date']}"
            )

        with col2:

            st.write(
                f"**{peso(expense['Amount'])}**"
            )

    # DELETE EXPENSE
    st.subheader("Delete an expense")

    selected = st.selectbox(
        "Choose expense",
        range(len(st.session_state.expenses)),
        format_func=lambda i:
            st.session_state.expenses[i]["Note"]
            + " - "
            + peso(st.session_state.expenses[i]["Amount"])
    )

    if st.button("Delete selected expense"):

        st.session_state.expenses.pop(selected)

        st.success("Expense deleted!")

        st.rerun()

    # CSV DOWNLOAD
    df = pd.DataFrame(
        st.session_state.expenses
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download expense records",
        data=csv,
        file_name="student_budget_records.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info(
        "Nothing added yet. Log your first expense above."
    )

# ==================================
# FOOTER
# ==================================

st.divider()

st.caption(
    "Student Budget & Expenses Tracker 🇵🇭 | "
    "Manage your money wisely!"
)
