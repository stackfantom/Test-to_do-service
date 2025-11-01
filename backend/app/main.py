import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Base
from database import engine
from auth import router as auth_router
from tasks import router as tasks_router
from pullendpoint import router as pull_router
from settings_routes import router as settings_router

from middleware import SecurityMiddleware 

load_dotenv()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Todo Service API")

frontend_url = os.getenv("FRONTEND_URL")

# -----------------------------
# CORS
# -----------------------------
origins = [frontend_url] if frontend_url else []

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], 
    allow_headers=["Authorization", "Content-Type"], 
)


# -----------------------------
# Security middleware
# -----------------------------
app.add_middleware(SecurityMiddleware)

# -----------------------------
# Роутеры
# -----------------------------
app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(pull_router)
app.include_router(settings_router)

# -----------------------------
# Проверка
# -----------------------------
@app.get("/ping")
def ping():
    return {"message": "pong"}
