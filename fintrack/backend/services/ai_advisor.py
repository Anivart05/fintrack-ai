import os
from dotenv import load_dotenv
from typing import Dict, Any, List
import json

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


def get_ai_advice(stats: Dict[str, Any], user_name: str) -> str:
    """Generate personalized financial advice using OpenAI via LangChain."""
    try:
        from langchain_openai import ChatOpenAI
        from langchain.prompts import ChatPromptTemplate
        from langchain.schema import HumanMessage, SystemMessage

        if not OPENAI_API_KEY or OPENAI_API_KEY == "sk-your-openai-api-key-here":
            return _generate_rule_based_advice(stats, user_name)

        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=OPENAI_API_KEY
        )

        overspending_text = ""
        if stats.get("overspending"):
            items = []
            for cat, data in stats["overspending"].items():
                items.append(f"- {cat}: spent ₹{data['spent']} vs budget ₹{data['budget']} ({data['over_by_pct']}% over)")
            overspending_text = "Overspending areas:\n" + "\n".join(items)

        category_text = "\n".join([f"- {k}: ₹{v}" for k, v in stats.get("by_category", {}).items()])

        prompt = f"""You are a friendly and expert personal finance advisor in India. 
Analyze this user's financial data and give specific, actionable advice.

User: {user_name}
Monthly Income: ₹{stats['total_income']:,.0f}
Total Expenses: ₹{stats['total_expenses']:,.0f}
Remaining Balance: ₹{stats['balance']:,.0f}
Savings Rate: {stats['savings_rate']:.1f}%

Spending by Category:
{category_text}

{overspending_text}

Give 4-5 specific, personalized recommendations. Be direct, use Indian Rupee context, 
mention specific percentages and amounts. Keep it under 300 words. Format with bullet points."""

        response = llm.invoke([HumanMessage(content=prompt)])
        return response.content

    except Exception as e:
        return _generate_rule_based_advice(stats, user_name)


def _generate_rule_based_advice(stats: Dict[str, Any], user_name: str) -> str:
    """Fallback rule-based advice when OpenAI is not configured."""
    advice_lines = [f"**Hello {user_name}! Here's your personalized financial analysis:**\n"]

    savings_rate = stats.get("savings_rate", 0)
    balance = stats.get("balance", 0)
    total_income = stats.get("total_income", 1)
    total_expenses = stats.get("total_expenses", 0)

    if savings_rate >= 30:
        advice_lines.append("✅ **Excellent savings rate!** You're saving {:.1f}% of your income — well above the recommended 20%. Keep it up!".format(savings_rate))
    elif savings_rate >= 20:
        advice_lines.append("👍 **Good savings rate of {:.1f}%.** The 50/30/20 rule suggests 20% savings — you're right on track!".format(savings_rate))
    elif savings_rate >= 10:
        advice_lines.append("⚠️ **Your savings rate is {:.1f}% — below the recommended 20%.** Try to reduce expenses by ₹{:,.0f}/month to hit your goal.".format(
            savings_rate, total_income * 0.20 - balance))
    else:
        advice_lines.append("🚨 **Critical: Your savings rate is only {:.1f}%.** Immediate action needed — you're at risk of financial instability. Target cutting ₹{:,.0f} in monthly expenses.".format(
            savings_rate, total_expenses - total_income * 0.8))

    overspending = stats.get("overspending", {})
    if overspending:
        advice_lines.append("\n**🔴 Overspending Alerts:**")
        for cat, data in overspending.items():
            advice_lines.append(f"• **{cat}**: You spent ₹{data['spent']:,.0f} but your budget allows ₹{data['budget']:,.0f}. That's **{data['over_by_pct']}% over budget** — reduce by ₹{data['spent'] - data['budget']:,.0f}.")

    by_category = stats.get("by_category", {})
    if by_category:
        top_cat = max(by_category, key=by_category.get)
        top_amount = by_category[top_cat]
        advice_lines.append(f"\n💡 **Biggest expense: {top_cat}** at ₹{top_amount:,.0f}. Consider if there are ways to reduce this by even 10% — that's ₹{top_amount * 0.1:,.0f}/month saved.")

    if balance > 0:
        advice_lines.append(f"\n📈 **You have ₹{balance:,.0f} available this month.** Invest at least 60% of this surplus for long-term wealth building.")

    advice_lines.append("\n💰 **Quick Tips:** Track daily coffee/tea expenses — they often add up to ₹2,000–5,000/month. Consider automating your savings on salary day.")

    return "\n".join(advice_lines)


def get_investment_suggestions(balance: float, risk_profile: str = "moderate") -> List[Dict]:
    """Return top 5 investment options based on available balance."""

    suggestions = [
        {
            "name": "Public Provident Fund (PPF)",
            "description": "Government-backed savings scheme with tax benefits under Section 80C. Lock-in period of 15 years.",
            "expected_return": "7.1% p.a. (tax-free)",
            "risk_level": "🟢 Very Low",
            "recommended_amount": round(balance * 0.25, 2),
            "icon": "🏛️"
        },
        {
            "name": "SIP in Equity Mutual Funds",
            "description": "Systematic Investment Plan in diversified equity funds. Best for long-term wealth creation (5+ years).",
            "expected_return": "12–15% p.a. (historical avg)",
            "risk_level": "🟡 Moderate-High",
            "recommended_amount": round(balance * 0.30, 2),
            "icon": "📈"
        },
        {
            "name": "National Pension Scheme (NPS)",
            "description": "Government pension scheme with extra ₹50,000 tax deduction under 80CCD(1B). Builds retirement corpus.",
            "expected_return": "9–12% p.a.",
            "risk_level": "🟡 Moderate",
            "recommended_amount": round(balance * 0.15, 2),
            "icon": "🧓"
        },
        {
            "name": "Fixed Deposits (FD)",
            "description": "Bank fixed deposits offer guaranteed returns. Ideal for emergency fund building. Choose 1–3 year tenures.",
            "expected_return": "6.5–7.5% p.a.",
            "risk_level": "🟢 Low",
            "recommended_amount": round(balance * 0.20, 2),
            "icon": "🏦"
        },
        {
            "name": "REITs / Index ETFs",
            "description": "Real Estate Investment Trusts or Nifty 50 ETFs give diversified market exposure with low cost. Great for beginners.",
            "expected_return": "10–14% p.a.",
            "risk_level": "🟡 Moderate",
            "recommended_amount": round(balance * 0.10, 2),
            "icon": "🏗️"
        },
    ]

    if balance < 5000:
        for s in suggestions:
            s["recommended_amount"] = max(100, s["recommended_amount"])

    return suggestions
