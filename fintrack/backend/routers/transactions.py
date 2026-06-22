from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db, Transaction
from backend.schemas import TransactionCreate, TransactionResponse
from typing import List, Optional
from datetime import date

router = APIRouter(prefix="/transactions", tags=["Transactions"])

EXPENSE_CATEGORIES = [
    "Food", "Transport", "Entertainment", "Shopping",
    "Healthcare", "Utilities", "Rent", "Education", "Other"
]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment Returns", "Gift", "Other"]


@router.get("/categories")
def get_categories():
    return {"expense": EXPENSE_CATEGORIES, "income": INCOME_CATEGORIES}


@router.post("/", response_model=TransactionResponse)
def add_transaction(txn: TransactionCreate, db: Session = Depends(get_db)):
    if txn.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="Type must be 'income' or 'expense'")
    db_txn = Transaction(
        user_id=txn.user_id,
        type=txn.type,
        category=txn.category,
        amount=txn.amount,
        description=txn.description,
        date=txn.date or date.today(),
    )
    db.add(db_txn)
    db.commit()
    db.refresh(db_txn)
    return db_txn


@router.get("/user/{user_id}", response_model=List[TransactionResponse])
def get_user_transactions(
    user_id: int,
    month: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Transaction).filter(Transaction.user_id == user_id)
    if month:
        year, mon = month.split("-")
        from datetime import date as dt
        start = dt(int(year), int(mon), 1)
        end = dt(int(year), int(mon), 28)
        query = query.filter(Transaction.date >= start, Transaction.date <= end)
    return query.order_by(Transaction.date.desc()).all()


@router.delete("/{txn_id}")
def delete_transaction(txn_id: int, db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(txn)
    db.commit()
    return {"message": "Deleted successfully"}
