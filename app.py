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

[data-testid="stExpander"] {
    background: #17233a;
    border: 1px solid #2a3a58;
    border-radius: 14px;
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
    if st.button(
        "Clear all data",
        help="Deletes your budget and ALL expenses. This cannot be undone."
    ):
        st.session_state.expenses = []
        st.session_state.budget = 0.0
        st.rerun()

# ==================================
# HOW TO USE (INSTRUCTIONS)
# ==================================

# Open by default for first-time users (no budget and no expenses yet)
first_time = (
    st.session_state.budget == 0
    and len(st.session_state.expenses) == 0
)

with st.expander("📖 How to use this app", expanded=first_time):

    st.markdown("""
**Follow these 4 simple steps:**

**Step 1 – Set your monthly budget**
Type the total amount of money you plan to spend this month in the
**Monthly budget** box (for example, your allowance).

**Step 2 – Add an expense**
Scroll down to **Add an expense**. Fill in the amount, choose a
category, write a short note (like *Lunch at the canteen*), pick the
date, then press **Add expense**.

**Step 3 – Check your balance**
The big number at the top shows how much money you have **left to
spend**. The bar shows how much of your budget is already used.

**Step 4 – Review your spending**
See **Where your money goes** to find out which category you spend
the most on. Your latest expenses are listed under **Recent expenses**.

---

**Color guide**
- 🟢 **Green** – you are within your budget
- 🟡 **Yellow** – you used 80% or more of your budget
- 🔴 **Red** – you went over your budget

**Good to know**
- Only expenses dated **this month** count toward your budget.
- Made a mistake? Use **Delete an expense** at the bottom.
- Press **Download expense records** to save a copy (CSV) before you
  close the page.
- ⚠️ Your data is **not saved permanently**. If you refresh or close
  the page, it will be erased, so download your records first.
- **Clear all data** removes everything and starts fresh.
""")

# ==================================
# MONTHLY BUDGET CARD
# ==================================

st.markdown("### 💰 Monthly Budget")

budget = st.number_input(
    "Monthly budget (₱)",
    min_value=0.0,
    step=100.0,
    value=float(st.session_state.budget),
    help="Step 1: Enter the total money you can spend this month."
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
    st.info(
        "👆 Step 1: Enter your monthly budget above to get started."
    )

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

st.caption(
    "Step 2: Fill in the details below, then press **Add expense**."
)

with st.form("expense_form", clear_on_submit=True):

    amount = st.number_input(
        "Amount (₱)",
        min_value=0.0,
        step=10.0,
        help="How much did you spend? Must be more than ₱0."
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
        ],
        help="Pick the type of expense so it shows in your chart."
    )

    note = st.text_input(
        "Note",
        placeholder="Lunch at the canteen",
        help="A short description so you remember what it was for."
    )

    expense_date = st.date_input(
        "Date",
        value=date.today(),
        help="Only expenses in the current month count toward your budget."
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
    st.info(
        "No expenses this month yet. Add one above and your "
        "spending chart will appear here."
    )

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

    st.caption(
        "Added something by mistake? Choose it below, then press "
        "**Delete selected expense**."
    )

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

    st.caption(
        "💾 Your data is erased when you close or refresh the page. "
        "Download a copy to keep it."
    )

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
