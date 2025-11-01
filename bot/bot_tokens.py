import asyncpg
from cryptography.fernet import Fernet
from config import BOT_DATABASE_URL, FERNET_KEY, BACKEND_URL
import aiohttp
import asyncio
import string
import secrets
import logging

logger = logging.getLogger(__name__)

# ----------------------------
# Конфигурация
# ----------------------------
fernet = Fernet(FERNET_KEY.encode())
pool: asyncpg.Pool | None = None

# ----------------------------
# Инициализация пула БД
# ----------------------------
async def init_pool():
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(BOT_DATABASE_URL)
        async with pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS bot_tokens (
                    user_id BIGINT PRIMARY KEY,
                    token TEXT NOT NULL
                )
            """)

# ----------------------------
# Работа с токенами пользователей
# ----------------------------
async def save_token(user_id: int, token: str):
    await init_pool()
    encrypted = fernet.encrypt(token.encode()).decode()
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO bot_tokens (user_id, token)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE SET token = EXCLUDED.token
        """, user_id, encrypted)

async def get_token(user_id: int) -> str | None:
    await init_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT token FROM bot_tokens WHERE user_id = $1", user_id
        )
        if row:
            return fernet.decrypt(row["token"].encode()).decode()
    return None

async def delete_token(user_id: int):
    await init_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM bot_tokens WHERE user_id = $1", user_id
        )

# ----------------------------
# Запрос токена с backend (POST /auth/token/permanent) с retry
# ----------------------------
async def fetch_backend_token(user_id: int, retries=5, delay=1) -> str:
    for attempt in range(1, retries + 1):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{BACKEND_URL}/auth/token/permanent",
                    json={"telegram_id": user_id}
                ) as resp:
                    text = await resp.text()
                    logger.info(f"Attempt {attempt}: status={resp.status}, body={text}")
                    if resp.status == 200:
                        data = await resp.json()
                        return data["token"]  # token ключ в ответе backend
        except Exception as e:
            logger.warning(f"Attempt {attempt} failed: {e}")
        await asyncio.sleep(delay)

    raise Exception("Не удалось получить токен с backend после нескольких попыток")

# ----------------------------
# Получение токена с fallback
# ----------------------------
async def get_or_create_token(user_id: int, length: int = 22) -> str:
    """
    Возвращает токен пользователя из локальной БД бота.
    Если токена нет, пытается получить с backend.
    Если backend недоступен — создаёт локальный временный токен.
    """
    # 1. Проверка локальной базы
    token = await get_token(user_id)
    if token:
        return token

    # 2. Попытка получить с backend
    try:
        token = await fetch_backend_token(user_id)
    except Exception as e:
        logger.warning(f"Backend недоступен, создаём локальный токен: {e}")
        alphabet = string.ascii_letters + string.digits
        token = ''.join(secrets.choice(alphabet) for _ in range(length))

    # 3. Сохраняем токен локально
    await save_token(user_id, token)
    return token
