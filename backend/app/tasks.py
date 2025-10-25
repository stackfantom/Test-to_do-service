from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import SessionLocal
from crud import create_task, get_tasks
from models import Task as TaskModel, AuthToken
from schemas import Task as TaskSchema, TaskCreate
from fastapi import Body

router = APIRouter(prefix="/tasks", tags=["tasks"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)):
    token_value = authorization.replace("Bearer ", "")
    token = db.query(AuthToken).filter(AuthToken.token == token_value).first()

    if not token or token.used:
        raise HTTPException(status_code=401, detail="Invalid or used token")

    if token.expires_at is not None and token.expires_at < token.created_at:
        raise HTTPException(status_code=401, detail="Expired token")

    return token.user


@router.post("/", response_model=TaskSchema)
def create_task_endpoint(task: TaskCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return create_task(db, user.id, task)

@router.get("/", response_model=list[TaskSchema])
def list_tasks(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return get_tasks(db, user.id)

@router.delete("/{task_id}")
def delete_task(task_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    task = db.query(TaskModel).filter(TaskModel.id == task_id, TaskModel.user_id == user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"status": "deleted"}

@router.patch("/{task_id}", response_model=TaskSchema)
def update_task_endpoint(
    task_id: int,
    task_update: dict = Body(...),
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task = db.query(TaskModel).filter(TaskModel.id == task_id, TaskModel.user_id == user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    for field, value in task_update.items():
        if hasattr(task, field):
            setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    return task
