from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import secrets
from fastapi import Depends, HTTPException
from models import User, AuthToken, Task, ConfirmedTelegramLogin
import schemas

# -----------------------------
# Пользователи
# -----------------------------
def get_user_by_telegram(db: Session, telegram_id: int) -> User | None:
    return db.query(User).filter(User.telegram_id == telegram_id).first()

def get_user_by_token(db: Session, token: str) -> User:

    auth_token = db.query(AuthToken).filter(AuthToken.token == token).first()
    if not auth_token:
        raise HTTPException(status_code=401, detail="Invalid token")

    if not auth_token.permanent and auth_token.expires_at and auth_token.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Token expired")

    user = db.query(User).filter(User.id == auth_token.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

def create_user(
    db: Session,
    email: str | None = None,
    password: str | None = None,
    telegram_id: int | None = None
) -> User:

    user = User(email=email, telegram_id=telegram_id)
    if password:
        user.set_password(password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_id(db: Session, user_id: int):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error fetching user: {str(e)}")


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()

def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if not user or not user.hashed_password:
        return None
    if not user.verify_password(password):
        return None
    return user

# -----------------------------
# Токены
# -----------------------------
def create_auth_token(
    db: Session,
    user_id: int,
    expire_minutes: int | None = 10,
    permanent: bool = False
) -> AuthToken:
    raw_token = secrets.token_urlsafe(16)
    token_value = raw_token.replace("-", "").replace("_", "")

    expires_at = None if permanent else (
        datetime.utcnow() + timedelta(minutes=expire_minutes)
        if expire_minutes else None
    )

    token = AuthToken(
        user_id=user_id,
        token=token_value,
        permanent=permanent,
        expires_at=expires_at,
        used=False,
    )
    db.add(token)
    db.commit()
    db.refresh(token)
    return token

def create_one_time_token(db: Session, user_id: int, expire_minutes: int = 10) -> AuthToken:
    return create_auth_token(db, user_id, expire_minutes=expire_minutes, permanent=False)

def verify_auth_token(db: Session, token_str: str, mark_used: bool = False) -> AuthToken | None:
    token = db.query(AuthToken).filter(AuthToken.token == token_str).first()
    if not token:
        return None

    if not token.permanent:
        if token.used:
            return None
        if token.expires_at and token.expires_at < datetime.utcnow():
            db.delete(token)
            db.commit()
            return None

    if mark_used and not token.permanent:
        token.used = True
        db.commit()
        db.refresh(token)

    return token

def mark_token_used(db: Session, token: AuthToken):
    token.used = True
    db.commit()
    db.refresh(token)
    return token

# -----------------------------
# Задачи (для полноты примера)
# -----------------------------
def get_tasks(db: Session, user_id: int):
    return db.query(Task).filter(Task.user_id == user_id).all()

def create_task(db: Session, user_id: int, task: schemas.TaskCreate):
    db_task = Task(**task.dict(), user_id=user_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# -----------------------------
# ConfirmedTelegramLogin
# -----------------------------
def save_confirmed_telegram_token(db: Session, login_id: str, token: str):
    obj = db.query(ConfirmedTelegramLogin).filter_by(login_id=login_id).first()
    if not obj:
        obj = ConfirmedTelegramLogin(login_id=login_id)
    obj.set_token(token)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_confirmed_telegram_token(db: Session, login_id: str) -> str | None:
    obj = db.query(ConfirmedTelegramLogin).filter_by(login_id=login_id).first()
    if obj:
        return obj.get_token()
    return None

def delete_confirmed_telegram_token(db: Session, login_id: str):
    obj = db.query(ConfirmedTelegramLogin).filter_by(login_id=login_id).first()
    if obj:
        db.delete(obj)
        db.commit()
