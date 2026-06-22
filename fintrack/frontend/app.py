import streamlit as st
import requests
import pandas as pd
from datetime import datetime, date
import base64
import json
import time

# ─── Config ───────────────────────────────────────────────────────────────────
API_URL = "http://localhost:8000"
st.set_page_config(
    page_title="FinTrack AI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #0F172A; color: #E2E8F0; }

    .main-header {
        background: linear-gradient(135deg, #6366F1 0%, #22D3EE 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { font-size: 2rem; font-weight: 700; margin: 0; color: white; }
    .main-header p { margin: 0.3rem 0 0; opacity: 0.85; font-size: 1rem; }

    .metric-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .metric-card .label { font-size: 0.78rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.4rem; }
    .metric-card .value { font-size: 1.75rem; font-weight: 700; }
    .metric-card .value.green { color: #10B981; }
    .metric-card .value.red { color: #EF4444; }
    .metric-card .value.blue { color: #6366F1; }
    .metric-card .value.yellow { color: #F59E0B; }

    .section-header {
        font-size: 1.1rem; font-weight: 600; color: #E2E8F0;
        border-left: 3px solid #6366F1;
        padding-left: 0.75rem;
        margin: 1.5rem 0 1rem;
    }

    .advice-box {
        background: linear-gradient(135deg, #1E293B, #0F172A);
        border: 1px solid #6366F1;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        line-height: 1.7;
    }

    .invest-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 0.75rem;
        transition: border-color 0.2s;
    }
    .invest-card:hover { border-color: #6366F1; }
    .invest-card .invest-title { font-size: 1rem; font-weight: 600; color: #E2E8F0; margin-bottom: 0.3rem; }
    .invest-card .invest-desc { font-size: 0.85rem; color: #94A3B8; margin-bottom: 0.5rem; }
    .invest-card .invest-meta { display: flex; gap: 1rem; font-size: 0.82rem; }
    .invest-card .invest-return { color: #10B981; font-weight: 500; }
    .invest-card .invest-amount { color: #6366F1; font-weight: 600; }

    .txn-row {
        display: flex; align-items: center; justify-content: space-between;
        padding: 0.65rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.4rem;
        background: #1E293B;
        border: 1px solid #334155;
    }
    .txn-row .txn-cat { font-weight: 500; font-size: 0.9rem; }
    .txn-row .txn-desc { font-size: 0.78rem; color: #94A3B8; }
    .txn-row .txn-amt.income { color: #10B981; font-weight: 600; }
    .txn-row .txn-amt.expense { color: #EF4444; font-weight: 600; }

    .over-badge {
        background: #EF444422;
        border: 1px solid #EF4444;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        margin: 0.4rem 0;
        font-size: 0.88rem;
    }

    .progress-bar-outer {
        background: #334155;
        border-radius: 99px;
        height: 10px;
        margin-top: 0.4rem;
    }
    .progress-bar-inner {
        height: 10px;
        border-radius: 99px;
    }

    div[data-testid="stSidebarContent"] { background-color: #0F172A; border-right: 1px solid #1E293B; }
    .stButton > button {
        background: linear-gradient(135deg, #6366F1, #22D3EE);
        color: white; border: none; border-radius: 8px;
        padding: 0.5rem 1.5rem; font-weight: 600; width: 100%;
        transition: opacity 0.2s;
    }
    .stButton > button:hover { opacity: 0.85; }
    .stSelectbox label, .stNumberInput label, .stTextInput label, .stDateInput label { color: #94A3B8 !important; font-size: 0.85rem; }
    .stSelectbox > div > div, .stNumberInput > div > div > input, .stTextInput > div > div > input {
        background: #1E293B !important; border-color: #334155 !important; color: #E2E8F0 !important;
    }
    .stTabs [data-baseweb="tab"] { background: transparent; color: #94A3B8; border: none; }
    .stTabs [aria-selected="true"] { background: #1E293B !important; color: #6366F1 !important; border-radius: 8px 8px 0 0; }
    .stTabs [data-baseweb="tab-list"] { background: transparent; border-bottom: 1px solid #334155; }
    div[data-testid="stMetric"] { background: #1E293B; border: 1px solid #334155; border-radius: 12px; padding: 1rem; }
    div[data-testid="stMetric"] label { color: #94A3B8 !important; }
    .stSuccess { background: #10B98122 !important; color: #10B981 !important; border-radius: 8px; }
    .stError { background: #EF444422 !important; color: #EF4444 !important; border-radius: 8px; }
    .stWarning { background: #F59E0B22 !important; color: #F59E0B !important; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)


# ─── API Helpers ──────────────────────────────────────────────────────────────
def api_get(path):
    try:
        r = requests.get(f"{API_URL}{path}", timeout=5)
        return r.json() if r.ok else None
    except Exception:
        return None


def api_post(path, data):
    try:
        r = requests.post(f"{API_URL}{path}", json=data, timeout=10)
        return r.json() if r.ok else None
    except Exception:
        return None


def api_delete(path):
    try:
        r = requests.delete(f"{API_URL}{path}", timeout=5)
        return r.ok
    except Exception:
        return False


def check_api():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        return r.ok
    except Exception:
        return False


# ─── Session State Init ───────────────────────────────────────────────────────
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "selected_month" not in st.session_state:
    st.session_state.selected_month = datetime.now().strftime("%Y-%m")


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 1.5rem;'>
        <div style='font-size:2.5rem;'>💰</div>
        <div style='font-size:1.3rem; font-weight:700; color:#E2E8F0;'>FinTrack AI</div>
        <div style='font-size:0.78rem; color:#64748B; margin-top:0.2rem;'>Smart Finance Advisor</div>
    </div>
    """, unsafe_allow_html=True)

    # API status
    api_ok = check_api()
    if api_ok:
        st.success("✅ API Connected")
    else:
        st.error("❌ API Offline — Start backend first")

    st.markdown("---")

    # User login / create
    st.markdown('<div class="section-header">👤 Profile</div>', unsafe_allow_html=True)

    users = api_get("/users/") or []
    user_options = {u["name"]: u for u in users}

    if users:
        selected_name = st.selectbox("Select existing user", ["➕ Create New"] + list(user_options.keys()))
        if selected_name != "➕ Create New":
            u = user_options[selected_name]
            st.session_state.user_id = u["id"]
            st.session_state.user_name = u["name"]
            st.caption(f"Income: ₹{u['monthly_income']:,.0f}/mo")
    else:
        selected_name = "➕ Create New"

    if not users or selected_name == "➕ Create New":
        with st.expander("Create New Profile", expanded=True):
            new_name = st.text_input("Your Name")
            new_email = st.text_input("Email")
            new_income = st.number_input("Monthly Income (₹)", min_value=0.0, step=1000.0)
            if st.button("Create Profile"):
                result = api_post("/users/", {"name": new_name, "email": new_email, "monthly_income": new_income})
                if result:
                    st.session_state.user_id = result["id"]
                    st.session_state.user_name = result["name"]
                    st.success(f"Welcome, {new_name}!")
                    time.sleep(0.5)
                    st.rerun()

    st.markdown("---")
    st.markdown('<div class="section-header">📅 Month</div>', unsafe_allow_html=True)
    months = [datetime(2025, m, 1).strftime("%Y-%m") for m in range(1, 13)] + \
             [datetime(2026, m, 1).strftime("%Y-%m") for m in range(1, 13)]
    current_idx = months.index(st.session_state.selected_month) if st.session_state.selected_month in months else 0
    st.session_state.selected_month = st.selectbox("View Month", months, index=current_idx)

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.75rem; color:#475569; text-align:center;'>
    Built with FastAPI + Streamlit + LangChain<br>
    <span style='color:#6366F1;'>FinTrack AI v1.0</span>
    </div>
    """, unsafe_allow_html=True)


# ─── MAIN CONTENT ─────────────────────────────────────────────────────────────
if not st.session_state.user_id:
    st.markdown("""
    <div class="main-header">
        <h1>💰 FinTrack AI</h1>
        <p>Your AI-powered personal finance tracker & advisor</p>
    </div>
    <div style='text-align:center; padding: 3rem; color: #64748B;'>
        <div style='font-size:4rem;'>👈</div>
        <h2 style='color:#94A3B8;'>Select or Create a Profile to Get Started</h2>
        <p>Track expenses, analyze spending patterns, and get AI-powered financial advice</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Header
st.markdown(f"""
<div class="main-header">
    <h1>💰 FinTrack AI</h1>
    <p>Welcome back, <strong>{st.session_state.user_name}</strong> — {st.session_state.selected_month}</p>
</div>
""", unsafe_allow_html=True)

# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "➕ Add Transaction", "🤖 AI Advisor", "📋 History"])


# ══════════════════════════════════════════════════════════════
# TAB 1 — DASHBOARD
# ══════════════════════════════════════════════════════════════
with tab1:
    summary = api_get(f"/analytics/summary/{st.session_state.user_id}?month={st.session_state.selected_month}")

    if not summary:
        st.info("No data yet — add some transactions to see your dashboard!")
    else:
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""<div class="metric-card">
                <div class="label">💵 Total Income</div>
                <div class="value green">₹{summary['total_income']:,.0f}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div class="metric-card">
                <div class="label">💸 Total Expenses</div>
                <div class="value red">₹{summary['total_expenses']:,.0f}</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            bal_color = "green" if summary['balance'] >= 0 else "red"
            st.markdown(f"""<div class="metric-card">
                <div class="label">🏦 Balance Left</div>
                <div class="value {bal_color}">₹{summary['balance']:,.0f}</div>
            </div>""", unsafe_allow_html=True)
        with col4:
            sav_color = "green" if summary['savings_rate'] >= 20 else ("yellow" if summary['savings_rate'] >= 10 else "red")
            st.markdown(f"""<div class="metric-card">
                <div class="label">📈 Savings Rate</div>
                <div class="value {sav_color}">{summary['savings_rate']:.1f}%</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("")

        # Budget usage progress bars
        if summary.get("by_category"):
            st.markdown('<div class="section-header">📊 Budget Usage by Category</div>', unsafe_allow_html=True)
            budget_pcts = {"Food": 0.15, "Transport": 0.10, "Entertainment": 0.05,
                           "Shopping": 0.10, "Healthcare": 0.08, "Utilities": 0.08,
                           "Rent": 0.30, "Education": 0.07, "Other": 0.07}
            total_income = summary["total_income"] or 1
            cols = st.columns(2)
            for i, (cat, amount) in enumerate(summary["by_category"].items()):
                budget = total_income * budget_pcts.get(cat, 0.07)
                pct = min(amount / budget * 100, 100) if budget > 0 else 0
                color = "#10B981" if pct < 75 else ("#F59E0B" if pct < 100 else "#EF4444")
                with cols[i % 2]:
                    st.markdown(f"""
                    <div style='margin-bottom:0.9rem;'>
                        <div style='display:flex;justify-content:space-between;font-size:0.85rem;'>
                            <span style='color:#E2E8F0;'>{cat}</span>
                            <span style='color:{color};'>₹{amount:,.0f} / ₹{budget:,.0f}</span>
                        </div>
                        <div class="progress-bar-outer">
                            <div class="progress-bar-inner" style="width:{pct:.1f}%;background:{color};"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # Overspending alerts
        if summary.get("overspending"):
            st.markdown('<div class="section-header">🚨 Overspending Alerts</div>', unsafe_allow_html=True)
            for cat, data in summary["overspending"].items():
                st.markdown(f"""<div class="over-badge">
                    🔴 <strong>{cat}</strong>: Spent ₹{data['spent']:,.0f} — <strong>{data['over_by_pct']}% over</strong> your ₹{data['budget']:,.0f} budget. 
                    Reduce by ₹{data['spent']-data['budget']:,.0f} to get back on track.
                </div>""", unsafe_allow_html=True)

        # Charts
        st.markdown('<div class="section-header">📈 Spending Charts</div>', unsafe_allow_html=True)
        charts = api_get(f"/analytics/charts/{st.session_state.user_id}?month={st.session_state.selected_month}")
        if charts:
            c1, c2 = st.columns(2)
            if charts.get("spending_pie"):
                with c1:
                    img_data = base64.b64decode(charts["spending_pie"])
                    st.image(img_data, use_column_width=True)
            if charts.get("trend_line"):
                with c2:
                    img_data = base64.b64decode(charts["trend_line"])
                    st.image(img_data, use_column_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 2 — ADD TRANSACTION
# ══════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">➕ Add New Transaction</div>', unsafe_allow_html=True)

    categories_data = api_get("/transactions/categories") or {"expense": [], "income": []}

    col1, col2 = st.columns([1, 1])
    with col1:
        txn_type = st.selectbox("Transaction Type", ["expense", "income"])
    with col2:
        cats = categories_data.get(txn_type, [])
        txn_category = st.selectbox("Category", cats)

    col3, col4 = st.columns([1, 1])
    with col3:
        txn_amount = st.number_input("Amount (₹)", min_value=0.01, step=100.0, format="%.2f")
    with col4:
        txn_date = st.date_input("Date", value=date.today())

    txn_desc = st.text_input("Description (optional)", placeholder="e.g. Grocery run at DMart")

    if st.button("💾 Add Transaction"):
        if txn_amount <= 0:
            st.error("Amount must be greater than 0")
        else:
            result = api_post("/transactions/", {
                "user_id": st.session_state.user_id,
                "type": txn_type,
                "category": txn_category,
                "amount": txn_amount,
                "description": txn_desc,
                "date": str(txn_date),
            })
            if result:
                icon = "💚" if txn_type == "income" else "💸"
                st.success(f"{icon} Transaction added: ₹{txn_amount:,.2f} in {txn_category}")
                time.sleep(0.3)
                st.rerun()
            else:
                st.error("Failed to add transaction. Check if backend is running.")

    # Quick stats inline
    st.markdown('<div class="section-header">📌 Quick Tips</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style='background:#1E293B;border-radius:12px;padding:1rem 1.5rem;font-size:0.88rem;color:#94A3B8;line-height:1.9;'>
    🎯 <strong style='color:#E2E8F0;'>50/30/20 Rule:</strong> 50% needs, 30% wants, 20% savings<br>
    🍕 <strong style='color:#E2E8F0;'>Food Budget:</strong> Aim to keep food expenses under 15% of income<br>
    🚗 <strong style='color:#E2E8F0;'>Transport:</strong> Keep under 10% — consider public transit or carpool<br>
    🎬 <strong style='color:#E2E8F0;'>Entertainment:</strong> Cap at 5% of monthly income<br>
    🏠 <strong style='color:#E2E8F0;'>Rent:</strong> Ideally under 30% of take-home pay
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# TAB 3 — AI ADVISOR
# ══════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">🤖 AI Financial Advisor</div>', unsafe_allow_html=True)

    if st.button("🔄 Generate AI Advice for This Month"):
        with st.spinner("Analyzing your finances with AI..."):
            advice_data = api_get(f"/analytics/advice/{st.session_state.user_id}?month={st.session_state.selected_month}")

        if advice_data:
            st.markdown("#### 📋 Personalized Analysis")
            st.markdown(f"""<div class="advice-box">{advice_data['advice'].replace(chr(10), '<br>')}</div>""",
                        unsafe_allow_html=True)

            # Investment suggestions
            st.markdown('<div class="section-header">💎 Top 5 Investment Options for You</div>', unsafe_allow_html=True)
            investments = advice_data.get("investments", [])
            balance = advice_data.get("stats", {}).get("balance", 0)

            if balance <= 0:
                st.warning("⚠️ No surplus available this month for investment. Focus on reducing expenses first.")
            else:
                st.info(f"💡 You have **₹{balance:,.0f}** available to invest this month. Here's how to deploy it:")
                for inv in investments:
                    st.markdown(f"""
                    <div class="invest-card">
                        <div class="invest-title">{inv['icon']} {inv['name']}</div>
                        <div class="invest-desc">{inv['description']}</div>
                        <div class="invest-meta">
                            <span>📈 <span class="invest-return">{inv['expected_return']}</span></span>
                            <span>⚡ Risk: {inv['risk_level']}</span>
                            <span class="invest-amount">💰 Invest: ₹{inv['recommended_amount']:,.0f}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.error("Could not generate advice. Make sure backend is running and you have transactions.")
    else:
        st.markdown("""
        <div style='background:#1E293B;border:1px dashed #334155;border-radius:12px;padding:2rem;text-align:center;color:#64748B;'>
            <div style='font-size:3rem;margin-bottom:1rem;'>🤖</div>
            <p style='color:#94A3B8;font-size:1rem;'>Click <strong>"Generate AI Advice"</strong> to get personalized insights based on your spending patterns.</p>
            <p style='font-size:0.85rem;'>The AI will analyze your income, expenses, and spending habits to provide tailored recommendations.</p>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# TAB 4 — HISTORY
# ══════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">📋 Transaction History</div>', unsafe_allow_html=True)

    transactions = api_get(f"/transactions/user/{st.session_state.user_id}?month={st.session_state.selected_month}") or []

    if not transactions:
        st.info("No transactions found for this month.")
    else:
        # Summary bar
        income_txns = [t for t in transactions if t["type"] == "income"]
        expense_txns = [t for t in transactions if t["type"] == "expense"]
        st.caption(f"Showing {len(transactions)} transactions — {len(income_txns)} income, {len(expense_txns)} expense")

        # Filter
        filter_type = st.radio("Filter by", ["All", "Income", "Expense"], horizontal=True)

        filtered = transactions
        if filter_type == "Income":
            filtered = income_txns
        elif filter_type == "Expense":
            filtered = expense_txns

        # Display transactions
        for txn in filtered:
            sign = "+" if txn["type"] == "income" else "-"
            amt_class = "income" if txn["type"] == "income" else "expense"
            desc = txn.get("description") or ""
            st.markdown(f"""
            <div class="txn-row">
                <div>
                    <div class="txn-cat">{'💚' if txn['type'] == 'income' else '💸'} {txn['category']}</div>
                    <div class="txn-desc">{txn['date']} {f'— {desc}' if desc else ''}</div>
                </div>
                <div class="txn-amt {amt_class}">{sign}₹{txn['amount']:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)

        # Export
        if st.button("📥 Export as CSV"):
            df = pd.DataFrame(filtered)
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"fintrack_{st.session_state.selected_month}.csv",
                mime="text/csv"
            )
