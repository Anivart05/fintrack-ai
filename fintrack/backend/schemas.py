from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date as date_type


class UserCreate(BaseModel):
    name: str
    email: str
    monthly_income: float = 0.0


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    monthly_income: float

    class Config:
        from_attributes = True


class TransactionCreate(BaseModel):
    user_id: int
    type: str  # "income" or "expense"
    category: str
    amount: float
    description: Optional[str] = ""
    date: Optional[date_type] = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    type: str
    category: str
    amount: float
    description: Optional[str]
    date: date_type

    class Config:
        from_attributes = True


class MonthlyStats(BaseModel):
    total_income: float
    total_expenses: float
    balance: float
    by_category: dict
    top_expense_category: str
    savings_rate: float


class InvestmentSuggestion(BaseModel):
    name: str
    description: str
    expected_return: str
    risk_level: str
    recommended_amount: float
