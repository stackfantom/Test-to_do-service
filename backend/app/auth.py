# app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta

from database import get_db
from models import AuthToken
from crud import (
    get_user_by_id,
    get_user_by_email,
    get_user_by_telegram,
    create_user,
    create_one_time_token,
    create_auth_token,
    verify_auth_token,
    authenticate_user,
    save_confirmed_telegram_token,
)
from config import BOT_USERNAME

router = APIRouter(prefix="/auth", tags=["auth"])


# -----------------------------
# Pydantic модели
# -----------------------------
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TelegramRequest(BaseModel):
    telegram_id: int

class OneTimeTokenRequest(BaseModel):
    user_id: int

class ConfirmTokenRequest(BaseModel):
    token: str
    telegram_id: int

class TelegramLinkRequest(BaseModel):
    user_id: int
    username: str | None = None

class ConfirmTelegramTokenRequest(BaseModel):
    token: str


# -----------------------------
# Вспомогательные функции
# -----------------------------
def get_user_by_token(db: Session, token_str: str):
    db_token = verify_auth_token(db, token_str)
    if not db_token:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db_token.user
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# -----------------------------
# Регистрация
# -----------------------------
@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if get_user_by_email(db, req.email):
        raise HTTPException(status_code=400, detail="Email already exists")
    user = create_user(db, email=req.email, password=req.password)
    token = create_auth_token(db, user.id, permanent=True)
    return {"user_id": user.id, "email": user.email, "access_token": token.token}


# -----------------------------
# Логин
# -----------------------------
@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_auth_token(db, user.id, permanent=True)
    return {"user_id": user.id, "email": user.email, "access_token": token.token}


# -----------------------------
# Telegram Permanent Token (для выдачи фронтенду)
# -----------------------------
@router.post("/token/permanent")
def generate_permanent_token(req: TelegramRequest, db: Session = Depends(get_db)):
    user = get_user_by_telegram(db, req.telegram_id)
    if not user:
        user = create_user(db, telegram_id=req.telegram_id)
    token = create_auth_token(db, user.id, permanent=True)
    return {"token": token.token}


# -----------------------------
# One-time Token (для привязки)
# -----------------------------
@router.post("/token/one-time")
def generate_one_time_token(req: OneTimeTokenRequest, db: Session = Depends(get_db)):
    user = get_user_by_id(db, req.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    token = create_one_time_token(db, user.id)
    return {"one_time_token": token.token, "expires_at": token.expires_at}


# -----------------------------
# Telegram login (через токен бота)
# -----------------------------
@router.post("/telegram-login")
def telegram_login(req: ConfirmTelegramTokenRequest, db: Session = Depends(get_db)):
    db_token = verify_auth_token(db, req.token)
    if not db_token:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = get_user_by_id(db, db_token.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    access_token = create_auth_token(db, user.id, permanent=True)
    return {"user_id": user.id, "username": user.username, "access_token": access_token.token}


@router.get("/telegram-token/{telegram_id}")
def get_telegram_token(telegram_id: int, db: Session = Depends(get_db)):
    """
    Возвращает постоянный access_token пользователя по telegram_id.
    Если пользователя нет — создаёт нового.
    """
    user = get_user_by_telegram(db, telegram_id)
    if not user:
        user = create_user(db, telegram_id=telegram_id)

    token = create_auth_token(db, user.id, permanent=True)
    return {"user_id": user.id, "telegram_id": telegram_id, "access_token": token.token}

# -----------------------------
# Telegram Link (опционально)
# -----------------------------
@router.post("/link")
def generate_telegram_link(req: TelegramLinkRequest, db: Session = Depends(get_db)):

    user = get_user_by_id(db, req.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    one_time_token_resp = generate_one_time_token(OneTimeTokenRequest(user_id=user.id), db)
    token = one_time_token_resp.get("one_time_token")
    if not token:
        raise HTTPException(status_code=500, detail="Не удалось создать одноразовый токен.")

    login_id = secrets.token_urlsafe(12)

    save_confirmed_telegram_token(db, login_id, token)

    link = f"https://t.me/{BOT_USERNAME}?start={token}_{login_id}"

    return {"link": link, "one_time_token": token, "login_id": login_id}


# -----------------------------
# Подтверждение токена из Telegram
# -----------------------------
@router.post("/confirm")
def confirm_token(req: ConfirmTokenRequest, db: Session = Depends(get_db)):
    """
    Подтверждение одноразового токена ботом. Возвращает постоянный access_token.
    """
    db_token = verify_auth_token(db, req.token)
    if not db_token:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = get_user_by_id(db, db_token.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.telegram_id:
        user.telegram_id = req.telegram_id
        db.commit()

    permanent_token = create_auth_token(db, user.id, permanent=True)
    return {"api_token": permanent_token.token, "user_id": user.id, "username": user.username}
