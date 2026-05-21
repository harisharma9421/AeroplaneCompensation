"""
/auth/signup · /auth/login · /auth/me

Response shape matches what the React frontend's authService expects:
    { token: string, user: { id, name, email, role } }
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User
from backend.security import (
    create_token, get_current_user, hash_password, verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupBody(BaseModel):
    name:     str       = Field(..., min_length=1, max_length=120)
    email:    EmailStr
    password: str       = Field(..., min_length=6, max_length=128)


class LoginBody(BaseModel):
    email:    EmailStr
    password: str


class AuthResponse(BaseModel):
    token: str
    user:  dict


@router.post("/signup", response_model=AuthResponse, status_code=201)
def signup(body: SignupBody, db: Session = Depends(get_db)):
    email = body.email.lower().strip()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

    user = User(
        name=body.name.strip(),
        email=email,
        password_hash=hash_password(body.password),
        role="USER",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return AuthResponse(token=create_token(user), user=user.public())


@router.post("/login", response_model=AuthResponse)
def login(body: LoginBody, db: Session = Depends(get_db)):
    email = body.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return AuthResponse(token=create_token(user), user=user.public())


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"user": user.public()}
