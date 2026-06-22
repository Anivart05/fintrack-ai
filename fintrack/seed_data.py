"""
Run this to populate the database with sample data for testing.
Usage: python seed_data.py
"""
import requests
from datetime import date, datetime
import random

API = "http://localhost:8000"

def seed():
    print("🌱 Seeding database with demo data...")

    # Create user
    user = requests.post(f"{API}/users/", json={
        "name": "Arjun Sharma",
        "email": "arjun@example.com",
        "monthly_income": 75000.0
    }).json()
    user_id = user["id"]
    print(f"✅ Created user: {user['name']} (ID: {user_id})")

    # Transactions for current month
    today = datetime.now()
    month = today.strftime("%Y-%m")
    year, mon = int(today.year), int(today.month)

    expenses = [
        ("expense", "Food", 3200, "Grocery shopping", 2),
        ("expense", "Food", 1800, "Restaurant & delivery", 5),
        ("expense", "Food", 900, "Swiggy/Zomato orders", 8),
        ("expense", "Transport", 2500, "Uber/Ola rides", 3),
        ("expense", "Transport", 800, "Petrol", 10),
        ("expense", "Rent", 18000, "Monthly rent", 1),
        ("expense", "Utilities", 3500, "Electricity + Internet", 4),
        ("expense", "Entertainment", 1200, "Netflix + Spotify", 6),
        ("expense", "Entertainment", 2000, "Movie outing", 12),
        ("expense", "Shopping", 4500, "Clothing purchase", 7),
        ("expense", "Shopping", 1800, "Online shopping", 15),
        ("expense", "Healthcare", 1500, "Medical checkup", 9),
        ("expense", "Education", 2500, "Online course", 11),
        ("income", "Salary", 75000, "Monthly salary", 1),
        ("income", "Freelance", 12000, "Freelance project", 14),
    ]

    for txn_type, cat, amount, desc, day in expenses:
        try:
            d = date(year, mon, day)
        except ValueError:
            d = date(year, mon, 1)
        r = requests.post(f"{API}/transactions/", json={
            "user_id": user_id,
            "type": txn_type,
            "category": cat,
            "amount": amount,
            "description": desc,
            "date": str(d),
        })
        print(f"  {'💸' if txn_type == 'expense' else '💚'} {cat}: ₹{amount}")

    print(f"\n✅ Done! Open Streamlit and select user: Arjun Sharma")
    print(f"   Month: {month}")

if __name__ == "__main__":
    try:
        r = requests.get(f"{API}/health", timeout=3)
        if r.ok:
            seed()
        else:
            print("❌ Backend not running. Start it first: uvicorn backend.main:app --reload")
    except Exception:
        print("❌ Cannot connect to backend. Run: uvicorn backend.main:app --reload")
