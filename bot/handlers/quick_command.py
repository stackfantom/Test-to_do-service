from aiogram import Router, types
from aiogram.filters import Command
from datetime import datetime, timedelta
from api import list_tasks
from handlers.utils import require_token, filter_tasks_by_date

router = Router()


# ----------------------------
# Вспомогательная функция форматирования списка задач
# ----------------------------
def format_tasks_preview(tasks: list[dict], title: str) -> str:
    text = f"{title}\n\n"
    for t in tasks:
        text += f"ID: {t['id']}\nЗаголовок: {t['title']}\nДедлайн: {t.get('deadline', '-')}\n\n"
    return text


# ----------------------------
# /today — задачи на сегодня
# ----------------------------
@router.message(Command("today"))
async def tasks_today(message: types.Message):
    token = await require_token(message)
    if not token:
        return

    user_id = message.from_user.id
    tasks = await list_tasks(user_id, token)

    start = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1) - timedelta(seconds=1)

    today_tasks = await filter_tasks_by_date(tasks, start, end)

    if not today_tasks:
        await message.answer("Задачи на сегодня не найдены.")
        return

    await message.answer(format_tasks_preview(today_tasks, "📌 Задачи на сегодня:"))


# ----------------------------
# /tomorrow — задачи на завтра
# ----------------------------
@router.message(Command("tomorrow"))
async def tasks_tomorrow(message: types.Message):
    token = await require_token(message)
    if not token:
        return

    user_id = message.from_user.id
    tasks = await list_tasks(user_id, token)

    start = (datetime.today() + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1) - timedelta(seconds=1)

    tomorrow_tasks = await filter_tasks_by_date(tasks, start, end)

    if not tomorrow_tasks:
        await message.answer("Задачи на завтра не найдены.")
        return

    await message.answer(format_tasks_preview(tomorrow_tasks, "📌 Задачи на завтра:"))


# ----------------------------
# /overdue — просроченные задачи
# ----------------------------
@router.message(Command("overdue"))
async def tasks_overdue(message: types.Message):
    token = await require_token(message)
    if not token:
        return

    user_id = message.from_user.id
    tasks = await list_tasks(user_id, token)

    now = datetime.now()
    overdue_tasks = []

    for t in tasks:
        dl = t.get("deadline")
        if not dl:
            continue
        try:
            dl_date = datetime.fromisoformat(dl)
            if dl_date < now:
                overdue_tasks.append(t)
        except ValueError:
            # Игнорируем некорректный формат даты
            continue

    if not overdue_tasks:
        await message.answer("Просроченные задачи не найдены.")
        return

    await message.answer(format_tasks_preview(overdue_tasks, "⚠️ Просроченные задачи:"))
