from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db, User
from backend.services.analytics import get_transactions_df, compute_monthly_stats, generate_spending_chart, generate_trend_chart
from backend.services.ai_advisor import get_ai_advice, get_investment_suggestions
from datetime import datetime

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary/{user_id}")
def get_summary(user_id: int, month: str = None, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not month:
        month = datetime.now().strftime("%Y-%m")

    df = get_transactions_df(db, user_id, month)
    stats = compute_monthly_stats(df, user.monthly_income)
    stats["month"] = month
    stats["user_name"] = user.name
    return stats


@router.get("/charts/{user_id}")
def get_charts(user_id: int, month: str = None, db: Session = Depends(get_db)):
    if not month:
        month = datetime.now().strftime("%Y-%m")
    df = get_transactions_df(db, user_id, month)
    stats = compute_monthly_stats(df, 0)

    spending_chart = generate_spending_chart(stats["by_category"])
    trend_chart = generate_trend_chart(df)
    return {
        "spending_pie": spending_chart,
        "trend_line": trend_chart,
    }


@router.get("/advice/{user_id}")
def get_advice(user_id: int, month: str = None, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not month:
        month = datetime.now().strftime("%Y-%m")

    df = get_transactions_df(db, user_id, month)
    stats = compute_monthly_stats(df, user.monthly_income)
    advice = get_ai_advice(stats, user.name)
    investments = get_investment_suggestions(max(stats["balance"], 0))
    return {
        "advice": advice,
        "investments": investments,
        "stats": stats
    }
