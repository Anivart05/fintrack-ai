# 💰 FinTrack AI — AI-Powered Personal Finance Tracker

> A full-stack Python fintech application with real AI integration, spending analytics, and personalized investment advice.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?logo=streamlit)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql)
![LangChain](https://img.shields.io/badge/LangChain-0.2-purple)

---

## 🌟 Features

| Feature | Details |
|---|---|
| 📊 **Smart Dashboard** | Real-time income/expense tracking with budget usage bars |
| 🤖 **AI Advisor** | GPT-powered personalized advice (LangChain + OpenAI) |
| 📈 **Visual Analytics** | Spending pie charts, category breakdowns, trend lines |
| 💎 **Investment Suggestions** | Top 5 India-specific investment options (PPF, SIP, NPS, FD, ETF) |
| 🚨 **Overspending Alerts** | Real-time alerts when you exceed category budgets |
| 📋 **Transaction History** | Filter, view, and export all transactions as CSV |
| 🏦 **MySQL Backend** | Persistent storage via SQLAlchemy ORM |
| 🔄 **Rule-based Fallback** | Works without OpenAI key — intelligent rule-based advice |

---

## 🏗️ Tech Stack

```
Frontend    │  Streamlit (dark-themed custom UI)
Backend     │  FastAPI + Uvicorn
Database    │  MySQL + SQLAlchemy ORM
Analytics   │  Pandas + NumPy + Matplotlib + Seaborn
AI Layer    │  LangChain + OpenAI GPT-3.5-turbo
Charts      │  Plotly + Matplotlib (base64 encoded)
```

---

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.10+
- MySQL 8.0+
- (Optional) OpenAI API key for AI advice

### 2. Clone & Install

```bash
# Clone the repository
git clone https://github.com/yourusername/fintrack-ai.git
cd fintrack-ai

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup MySQL Database

```sql
-- In MySQL shell:
CREATE DATABASE fintrack;
```

### 4. Configure Environment

```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your details:
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/fintrack
OPENAI_API_KEY=sk-your-key-here   # Optional — app works without it
```

### 5. Start the Backend

```bash
# From project root
uvicorn backend.main:app --reload --port 8000
```

Visit: http://localhost:8000/docs for the interactive API docs

### 6. Start the Frontend

```bash
# In a new terminal
streamlit run frontend/app.py
```

Visit: http://localhost:8501

### 7. (Optional) Seed Demo Data

```bash
python seed_data.py
```

---

## 📁 Project Structure

```
fintrack-ai/
├── backend/
│   ├── main.py              # FastAPI app entrypoint
│   ├── database.py          # SQLAlchemy models & connection
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── routers/
│   │   ├── users.py         # User CRUD endpoints
│   │   ├── transactions.py  # Transaction endpoints
│   │   └── analytics.py     # Analytics & advice endpoints
│   └── services/
│       ├── analytics.py     # Pandas/NumPy analysis + chart generation
│       └── ai_advisor.py    # LangChain + OpenAI integration
├── frontend/
│   └── app.py               # Streamlit UI (all tabs + styling)
├── database/
│   └── init.sql             # Database initialization SQL
├── seed_data.py             # Demo data seeder
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/users/` | Create new user profile |
| `GET` | `/users/` | List all users |
| `POST` | `/transactions/` | Add income/expense |
| `GET` | `/transactions/user/{id}` | Get user's transactions |
| `DELETE` | `/transactions/{id}` | Delete a transaction |
| `GET` | `/analytics/summary/{id}` | Monthly stats (income, expenses, balance) |
| `GET` | `/analytics/charts/{id}` | Base64-encoded chart images |
| `GET` | `/analytics/advice/{id}` | AI advice + investment suggestions |

---

## 💡 How the AI Works

1. **Data Collection**: Pandas aggregates your transactions into spending by category
2. **Budget Analysis**: NumPy computes deviation from recommended budget percentages  
3. **AI Prompt**: Formatted financial summary sent to GPT-3.5-turbo via LangChain
4. **Fallback**: If no OpenAI key, a sophisticated rule-based system generates advice
5. **Investment Logic**: Balance is split across 5 investment vehicles based on India-specific products

---

## 📊 Budget Allocation Model

| Category | Recommended % |
|---|---|
| Rent | 30% |
| Food | 15% |
| Transport | 10% |
| Shopping | 10% |
| Healthcare | 8% |
| Utilities | 8% |
| Education | 7% |
| Other | 7% |
| Entertainment | 5% |

---

## 🎯 Resume Highlights

- ✅ **Full-stack Python** — FastAPI backend + Streamlit frontend
- ✅ **Real AI integration** — LangChain + OpenAI (not just a chatbot)
- ✅ **Data science** — Pandas, NumPy for financial analysis
- ✅ **Visualization** — Matplotlib charts served as base64 images
- ✅ **Production patterns** — SQLAlchemy ORM, environment configs, REST API
- ✅ **India-first** — Budget advice and investment options tailored for Indian users

---

## 🔮 Future Enhancements

- [ ] JWT Authentication
- [ ] PDF monthly reports
- [ ] SMS/Email budget alerts
- [ ] Bank statement import (CSV/PDF)
- [ ] Mobile app (React Native)
- [ ] Recurring transactions
- [ ] Goal tracking (vacation, emergency fund)

---

## 📄 License

MIT License — feel free to use for your portfolio!
