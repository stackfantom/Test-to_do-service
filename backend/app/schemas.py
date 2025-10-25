from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional


# ---------- Пользователь ----------

class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str
    telegram_id: Optional[int] = None


class User(UserBase):
    id: int
    telegram_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True  # ORM режим для SQLAlchemy


# ---------- Авторизация ----------

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    user_id: int
    email: EmailStr


# ---------- Задачи ----------

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    category: Optional[str] = None
    deadline: Optional[datetime] = None


class TaskCreate(TaskBase):
    pass


class Task(TaskBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
