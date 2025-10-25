from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import crud, schemas
from database import get_db

router = APIRouter(prefix="/settings", tags=["settings"])

# Получение пользователя по токену
@router.get("/me", response_model=schemas.User)
def get_me(
    authorization: str = Header(...),  # "Bearer <token>"
    db: Session = Depends(get_db)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid header")
    token = authorization.split(" ")[1]
    user = crud.get_user_by_token(db, token)
    return schemas.User.from_orm(user)  # важно для совместимости с Pydantic

# Обновление email/password
class UpdateUserRequest(schemas.UserBase):
    password: Optional[str] = None

@router.post("/update", response_model=schemas.User)
def update_user(
    data: UpdateUserRequest,
    authorization: str = Header(...),
    db: Session = Depends(get_db)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid header")
    token = authorization.split(" ")[1]
    user = crud.get_user_by_token(db, token)

    if data.email:
        user.email = data.email
    if data.password:
        user.set_password(data.password)

    db.commit()
    db.refresh(user)
    return schemas.User.from_orm(user)

# Привязка Telegram
@router.post("/link-telegram")
def link_telegram(
    authorization: str = Header(...),
    db: Session = Depends(get_db)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid header")
    token = authorization.split(" ")[1]
    user = crud.get_user_by_token(db, token)

    # Генерация ссылки на бота (пример)
    link = f"https://t.me/blitztetris_bot?start=user_{user.id}"
    return {"link": link}
