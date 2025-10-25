import asyncpg
from cryptography.fernet import Fernet
from config import BOT_DATABASE_URL, FERNET_KEY
import string
import secrets

# ----------------------------
# Конфигурация
# ----------------------------
fernet = Fernet(FERNET_KEY.encode())
pool: asyncpg.Pool | None = None

# ----------------------------
# Инициализация пула БД
# ----------------------------
async def init_pool():
    """Инициализация пула соединений с БД и создание таблицы при необходимости."""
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
    """Сохраняем токен пользователя (шифруем)."""
    await init_pool()
    encrypted = fernet.encrypt(token.encode()).decode()
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO bot_tokens (user_id, token)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE SET token = EXCLUDED.token
        """, user_id, encrypted)

async def get_token(user_id: int) -> str | None:
    """Получаем токен пользователя (расшифровываем)."""
    await init_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT token FROM bot_tokens WHERE user_id = $1", user_id
        )
        if row:
            return fernet.decrypt(row["token"].encode()).decode()
    return None

async def delete_token(user_id: int):
    """Удаляем токен пользователя."""
    await init_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM bot_tokens WHERE user_id = $1", user_id
        )

async def get_or_create_token(user_id: int, length: int = 22) -> str:
    """
    Возвращает токен пользователя, если он есть,
    иначе создаёт новый короткий токен, шифрует и сохраняет.
    """
    token = await get_token(user_id)
    if token:
        return token

    # Генерируем короткий токен (Base62)
    alphabet = string.ascii_letters + string.digits
    token = ''.join(secrets.choice(alphabet) for _ in range(length))
    await save_token(user_id, token)
    return token