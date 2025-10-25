from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, TIMESTAMP, BigInteger
from sqlalchemy.orm import relationship
from database import Base
from passlib.hash import bcrypt
from cryptography.fernet import Fernet
from config import FERNET_KEY

fernet = Fernet(FERNET_KEY.encode())

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), unique=True, nullable=True)
    email = Column(String(255), unique=True, nullable=True)
    hashed_password = Column(String(255), nullable=True)
    telegram_id = Column(BigInteger, unique=True, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    tasks = relationship("Task", back_populates="user", cascade="all, delete")
    tokens = relationship("AuthToken", back_populates="user", cascade="all, delete")

    # -----------------------------
    # Методы для работы с паролем
    # -----------------------------
    def set_password(self, password: str):
        self.hashed_password = bcrypt.hash(password[:72])

    def verify_password(self, password: str) -> bool:
        return bcrypt.verify(password[:72], self.hashed_password)


class AuthToken(Base):
    __tablename__ = "auth_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    token = Column(String(255), unique=True, index=True)
    expires_at = Column(TIMESTAMP, nullable=True)
    used = Column(Boolean, default=False)
    permanent = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    user = relationship("User", back_populates="tokens")

class ConfirmedTelegramLogin(Base):
    __tablename__ = "confirmed_telegram_logins"

    login_id = Column(String(255), primary_key=True, index=True)
    token = Column(String(255), nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    def set_token(self, plain_token: str):
        self.token = fernet.encrypt(plain_token.encode()).decode()

    def get_token(self) -> str:
        return fernet.decrypt(self.token.encode()).decode()

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    title = Column(String(255))
    description = Column(Text)
    status = Column(String(50), default="todo")
    category = Column(String(100), nullable=True)
    deadline = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="tasks")
