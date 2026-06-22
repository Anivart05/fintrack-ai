from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import init_db
from backend.routers import users, transactions, analytics

app = FastAPI(
    title="FinTrack AI - Personal Finance Tracker",
    description="AI-Powered Personal Finance Tracker & Advisor",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(analytics.router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {
        "message": "FinTrack AI API is running 🚀",
        "docs": "/docs",
        "status": "healthy"
    }


@app.get("/health")
def health():
    return {"status": "ok"}
