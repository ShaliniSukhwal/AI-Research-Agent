
from fastapi import FastAPI
from pydantic import BaseModel

from agent import research
from backend.app.database.connection import check_database_connection
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.schemas.auth import LoginRequest
from backend.app.core.security import verify_password
from backend.app.core.security import verify_password, create_access_token
from backend.app.core.dependencies import get_current_user, require_admin
from backend.app.core.dependencies import get_current_user, require_admin
from backend.app.routes.admin import router as admin_router
from backend.app.routes.documents import router as documents_router
from backend.app.routes import web
from backend.app.routes import research
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes.chats import router as chats_router


app = FastAPI(
    swagger_ui_parameters={
        "persistAuthorization": True
    }
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(admin_router)
app.include_router(documents_router)
app.include_router(web.router)
app.include_router(research.router)
app.include_router(chats_router)

class ResearchRequest(BaseModel):
    question: str


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "AI Research Agent backend is running"
    }


@app.post("/research")
def research_question(data: ResearchRequest):
    result = research(data.question)

    return {
        "answer": result
    }

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

def get_db():
    with SessionLocal() as db:
         yield db

@app.get("/health/db")
def database_health():
    try:
        database_name = check_database_connection()

        return {
            "status": "connected",
            "database": database_name
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database service unavailable"
        )

@app.post("/auth/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.scalar(
        select(User).where(
            User.email == str(data.email).lower()
        )
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(
            data.password,
            user.password_hash
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    
    access_token = create_access_token(user.id)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }


@app.get("/auth/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


@app.get("/admin/dashboard")
def admin_dashboard(
    current_user: User = Depends(require_admin)
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin": current_user.name
    }

@app.get("/auth/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }