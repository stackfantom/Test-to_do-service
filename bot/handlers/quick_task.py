# handlers/quick_task.py
from aiogram import Router, types
from api import create_task, update_task
from handlers.utils import require_token, parse_quick_task
from datetime import datetime

router = Router()

@router.message()
async def quick_create_task(message: types.Message):
    """
    Быстрое создание задачи через текст:
    'Создать задачу "Название" на сегодня/завтра/DD-MM[/YYYY]'
    """
    text = message.text.strip()
    if not text or text.startswith("/"):
        return

    title, deadline_api = parse_quick_task(text)
    if not title:
        return

    token = await require_token(message)
    if not token:
        return

    user_id = message.from_user.id

    # --- Создаем минимальную задачу ---
    task = await create_task(user_id, title, description="-", token=token)
    task_id = task.get("id")
    if not task_id:
        await message.answer("❌ Не удалось создать задачу.")
        return

    # --- Обновляем дополнительные поля ---
    update_data = {"status": "todo", "category": "-"}
    if deadline_api:
        update_data["deadline"] = deadline_api
    await update_task(task_id, update_data, token)

    # --- Форматируем дедлайн для пользователя ---
    if deadline_api:
        try:
            deadline_user = datetime.strptime(deadline_api, "%Y-%m-%d").strftime("%d-%m-%Y")
        except Exception:
            deadline_user = deadline_api
    else:
        deadline_user = "-"

    await message.answer(
        f"✅ Задача создана!\n\n"
        f"ID: {task_id}\n"
        f"Заголовок: {title}\n"
        f"Дедлайн: {deadline_user}"
    )
