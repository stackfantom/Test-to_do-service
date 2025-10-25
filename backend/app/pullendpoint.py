from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
import crud

router = APIRouter(prefix="/pull", tags=["pull"])

# -----------------------------
# Pydantic модель ответа
# -----------------------------
class PullTokenResponse(BaseModel):
    token: str

# -----------------------------
# GET Pull Token по login_id
# -----------------------------
@router.get("/token/{login_id}", response_model=PullTokenResponse)
def pull_token(login_id: str, db: Session = Depends(get_db)):
    token = crud.get_confirmed_telegram_token(db, login_id)
    if not token:
        raise HTTPException(status_code=404, detail="Токен не найден")

    crud.delete_confirmed_telegram_token(db, login_id)

    return {"token": token}
