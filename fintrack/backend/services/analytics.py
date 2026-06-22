import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from backend.database import Transaction
from datetime import datetime, date
from typing import List, Dict, Any
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import io
import base64
import seaborn as sns


CATEGORY_BUDGETS = {
    "Food": 0.15,
    "Transport": 0.10,
    "Entertainment": 0.05,
    "Shopping": 0.10,
    "Healthcare": 0.08,
    "Utilities": 0.08,
    "Rent": 0.30,
    "Education": 0.07,
    "Other": 0.07,
}


def get_transactions_df(db: Session, user_id: int, month: str = None) -> pd.DataFrame:
    query = db.query(Transaction).filter(Transaction.user_id == user_id)
    if month:
        year, mon = month.split("-")
        query = query.filter(
            Transaction.date >= date(int(year), int(mon), 1),
            Transaction.date <= date(int(year), int(mon), 28)
        )
    rows = query.all()
    if not rows:
        return pd.DataFrame()
    data = [
        {
            "id": r.id,
            "type": r.type,
            "category": r.category,
            "amount": r.amount,
            "description": r.description,
            "date": r.date,
        }
        for r in rows
    ]
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df


def compute_monthly_stats(df: pd.DataFrame, monthly_income: float) -> Dict[str, Any]:
    if df.empty:
        return {
            "total_income": monthly_income,
            "total_expenses": 0.0,
            "balance": monthly_income,
            "by_category": {},
            "top_expense_category": "N/A",
            "savings_rate": 100.0,
            "overspending": {},
        }

    expenses_df = df[df["type"] == "expense"]
    income_df = df[df["type"] == "income"]

    total_expenses = float(expenses_df["amount"].sum()) if not expenses_df.empty else 0.0
    extra_income = float(income_df["amount"].sum()) if not income_df.empty else 0.0
    total_income = monthly_income + extra_income
    balance = total_income - total_expenses
    savings_rate = ((total_income - total_expenses) / total_income * 100) if total_income > 0 else 0.0

    by_category = {}
    if not expenses_df.empty:
        by_category = expenses_df.groupby("category")["amount"].sum().to_dict()
        by_category = {k: round(float(v), 2) for k, v in by_category.items()}

    top_expense_category = max(by_category, key=by_category.get) if by_category else "N/A"

    overspending = {}
    for cat, amount in by_category.items():
        budget_pct = CATEGORY_BUDGETS.get(cat, 0.07)
        budget_amount = total_income * budget_pct
        if amount > budget_amount:
            overspending[cat] = {
                "spent": round(amount, 2),
                "budget": round(budget_amount, 2),
                "over_by_pct": round(((amount - budget_amount) / budget_amount) * 100, 1),
            }

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "balance": round(balance, 2),
        "by_category": by_category,
        "top_expense_category": top_expense_category,
        "savings_rate": round(savings_rate, 2),
        "overspending": overspending,
    }


def generate_spending_chart(by_category: dict) -> str:
    if not by_category:
        return ""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor("#0F172A")
    for ax in axes:
        ax.set_facecolor("#1E293B")

    colors = ["#6366F1", "#22D3EE", "#F59E0B", "#10B981", "#EF4444", "#A78BFA", "#FB923C", "#34D399"]
    categories = list(by_category.keys())
    amounts = list(by_category.values())

    # Pie chart
    wedges, texts, autotexts = axes[0].pie(
        amounts, labels=categories, autopct="%1.1f%%",
        colors=colors[:len(categories)], startangle=90,
        wedgeprops={"edgecolor": "#0F172A", "linewidth": 2}
    )
    for text in texts:
        text.set_color("white")
        text.set_fontsize(9)
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontsize(8)
    axes[0].set_title("Spending by Category", color="white", fontsize=13, pad=15)

    # Bar chart
    bars = axes[1].barh(categories, amounts, color=colors[:len(categories)], edgecolor="#0F172A", height=0.6)
    axes[1].set_xlabel("Amount (₹)", color="#94A3B8", fontsize=10)
    axes[1].set_title("Category Breakdown", color="white", fontsize=13, pad=15)
    axes[1].tick_params(colors="#94A3B8")
    for spine in axes[1].spines.values():
        spine.set_edgecolor("#334155")
    for bar, amount in zip(bars, amounts):
        axes[1].text(bar.get_width() + max(amounts) * 0.01, bar.get_y() + bar.get_height() / 2,
                     f"₹{amount:,.0f}", va="center", color="white", fontsize=9)

    plt.tight_layout(pad=2.0)
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    return encoded


def generate_trend_chart(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    monthly = df.groupby(["month", "type"])["amount"].sum().unstack(fill_value=0).reset_index()
    fig, ax = plt.subplots(figsize=(12, 5))
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#1E293B")

    if "expense" in monthly.columns:
        ax.plot(monthly["month"], monthly["expense"], color="#EF4444", marker="o",
                linewidth=2.5, markersize=7, label="Expenses")
        ax.fill_between(monthly["month"], monthly["expense"], alpha=0.15, color="#EF4444")
    if "income" in monthly.columns:
        ax.plot(monthly["month"], monthly["income"], color="#10B981", marker="s",
                linewidth=2.5, markersize=7, label="Income")
        ax.fill_between(monthly["month"], monthly["income"], alpha=0.15, color="#10B981")

    ax.set_title("Income vs Expenses Trend", color="white", fontsize=14, pad=15)
    ax.set_xlabel("Month", color="#94A3B8", fontsize=11)
    ax.set_ylabel("Amount (₹)", color="#94A3B8", fontsize=11)
    ax.tick_params(colors="#94A3B8")
    ax.legend(facecolor="#1E293B", edgecolor="#334155", labelcolor="white")
    for spine in ax.spines.values():
        spine.set_edgecolor("#334155")
    ax.grid(axis="y", color="#334155", linestyle="--", alpha=0.5)
    plt.xticks(rotation=45)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    return encoded
