import logging
from datetime import datetime
import httpx
from config import BACKEND_URL

logger = logging.getLogger(__name__)

API_URL = BACKEND_URL or "http://backend:8000"
DEFAULT_TIMEOUT = 10  # секунд

# ----------------------------
# Универсальный HTTP-запрос к backend
# ----------------------------
async def request(method: str, endpoint: str, json: dict | None = None, token: str | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    url = f"{API_URL}{endpoint}"

    try:
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT, follow_redirects=True) as client:
            resp = await client.request(method, url, json=json, headers=headers)
            try:
                data = resp.json()
            except Exception:
                data = {"error": "Invalid JSON response", "text": resp.text}

            if resp.status_code >= 400:
                logger.warning("Ошибка запроса %s %s: %s", method, url, data)
            else:
                logger.info("Успешный запрос %s %s: %s", method, url, data)

            return data

    except httpx.RequestError as e:
        logger.exception("RequestError при запросе %s %s: %s", method, url, e)
        return {"error": str(e)}
    except httpx.TimeoutException:
        logger.exception("Timeout при запросе %s %s", method, url)
        return {"error": "Request timed out"}

# ----------------------------
# Токены и привязка
# ----------------------------
async def generate_permanent_token(telegram_id: int) -> dict:
    """Создаёт или возвращает постоянный токен для Telegram пользователя"""
    return await request("POST", "/auth/token/permanent", json={"telegram_id": telegram_id})

async def generate_one_time_token(user_id: int) -> dict:
    """Генерирует одноразовый токен для входа на сайт или привязки"""
    return await request("POST", "/auth/token/one-time", json={"user_id": user_id})

async def activate_token(token: str, telegram_id: int, login_id: str) -> dict:
    if not token or not telegram_id or not login_id:
        raise ValueError("token, telegram_id, и login_id должны быть предоставлены.")
    return await request(
        "POST",
        "/auth/confirm",
        json={"token": token, "telegram_id": telegram_id, "login_id": login_id}
    )


async def generate_link(user_id: int) -> dict:
    """
    Генерация ссылки авторизации для Telegram пользователя.
    Возвращает одноразовый токен и login_id.
    """
    return await request("POST", "/auth/link", json={"user_id": user_id})

# ----------------------------
# Задачи (не менялись)
# ----------------------------
async def create_task(
    user_id: int,
    title: str,
    description: str | None = None,
    status: str | None = None,
    category: str | None = None,
    deadline: datetime | None = None,
    token: str | None = None
) -> dict:
    payload = {
        "user_id": user_id,
        "title": title,
        "description": description or "-",
        "status": status or "todo",
        "category": category or "-",
        "deadline": deadline.isoformat() if deadline else None,
    }
    return await request("POST", "/tasks", json=payload, token=token)

async def list_tasks(user_id: int, token: str) -> list[dict]:
    resp = await request("GET", "/tasks", token=token)
    return resp if isinstance(resp, list) else []

async def get_task(user_id: int, task_id: int, token: str) -> dict:
    tasks = await list_tasks(user_id, token)
    for task in tasks:
        if task["id"] == task_id:
            return task
    return {"error": "Task not found"}

async def update_task(task_id: int, data: dict, token: str) -> dict:
    return await request("PATCH", f"/tasks/{task_id}", json=data, token=token)

async def delete_task(task_id: int, token: str) -> dict:
    return await request("DELETE", f"/tasks/{task_id}", token=token)

async def confirm_telegram_token(token: str, telegram_id: int, login_id: str) -> dict:
    return await request(
        "POST",
        "/auth/confirm",
        json={"token": token, "telegram_id": telegram_id, "login_id": login_id}
    )
