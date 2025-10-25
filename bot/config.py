import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()

# ----------------------------
# Конфигурация бота
# ----------------------------
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")  # токен Telegram-бота
BOT_USERNAME = os.getenv("BOT_USERNAME")     # имя бота

# ----------------------------
# Внешние сервисы
# ----------------------------
BACKEND_URL = os.getenv("BACKEND_URL")       # URL бекенда
FRONTEND_URL = os.getenv("FRONTEND_URL")     # URL фронта

# ----------------------------
# База данных
# ----------------------------
BOT_DATABASE_URL = os.getenv("BOT_DATABASE_URL") 

# ----------------------------
# Ключи шифрования
# ----------------------------
SECRET_KEY = os.getenv("SECRET_KEY")         # секретный ключ
FERNET_KEY = os.getenv("FERNET_KEY")         # ключ для Fernet шифрования
