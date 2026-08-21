"""
Ignition Auth Kit — production-ready FastAPI + JWT + SQLite starter.

Run with: uvicorn app.main:app --reload
Docs at:  http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database import Base, engine
from app.routers import auth, users

# Creates tables on startup. Swap for Alembic migrations in a real production app.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="JWT authentication starter kit — register, login, refresh, role-based access.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your real frontend origin(s) in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "online", "app": settings.APP_NAME}
