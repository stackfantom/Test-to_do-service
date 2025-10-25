# handlers/show_tasks.py
from aiogram import Router, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from api import list_tasks
from handlers.utils import require_token
import html
from datetime import datetime

router = Router()


# --- Вспомогательная функция форматирования даты ---
def format_date(date_str: str) -> str:
    if not date_str:
        return "-"
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d-%m-%Y")
    except Exception:
        return date_str


# --- Показ списка задач в виде кнопок ---
async def show_tasks_inline(callback: types.CallbackQuery):
    token = await require_token(callback)
    if not token:
        return

    user_id = callback.from_user.id
    tasks = await list_tasks(user_id, token)

    if not tasks:
        await callback.message.edit_text("У вас пока нет задач.", reply_markup=None)
        await callback.answer()
        return

    # Формируем кнопки задач
    kb_buttons = [
        [
            InlineKeyboardButton(
                text=f"{task['title']}" + (f" 📅 {format_date(task.get('deadline'))}" if task.get('deadline') else ""),
                callback_data=f"task:{task['id']}"
            )
        ]
        for task in tasks
    ]
    kb_buttons.append([InlineKeyboardButton(text="⬅️ Главное меню", callback_data="menu:main")])

    kb = InlineKeyboardMarkup(inline_keyboard=kb_buttons)
    await callback.message.edit_text("📋 Выберите задачу:", reply_markup=kb)
    await callback.answer()


# --- Показ подробностей одной задачи ---
async def show_task_detail(callback: types.CallbackQuery, task: dict):
    text = (
        f"📌 <b>{html.escape(task['title'])}</b>\n"
        f"ID: {task['id']}\n"
        f"Описание: {html.escape(task.get('description') or '-')}\n"
        f"Статус: {html.escape(task.get('status') or '-')}\n"
        f"Категория: {html.escape(task.get('category') or '-')}\n"
        f"Дедлайн: {format_date(task.get('deadline'))}\n"
        f"Создано: {format_date(task.get('created_at'))}\n"
        f"Обновлено: {format_date(task.get('updated_at'))}"
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"edit:{task['id']}"),
                InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete:{task['id']}")
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад к списку", callback_data="back_to_list")
            ]
        ]
    )

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    await callback.answer()


# --- Хендлер кнопок выбора задачи ---
@router.callback_query(lambda c: c.data.startswith("task:"))
async def task_button(callback: types.CallbackQuery):
    token = await require_token(callback)
    if not token:
        return

    task_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    tasks = await list_tasks(user_id, token)

    task = next((t for t in tasks if t['id'] == task_id), None)
    if not task:
        await callback.message.answer("❌ Задача не найдена.")
        return

    await show_task_detail(callback, task)


# --- Хендлер кнопки "Назад к списку" ---
@router.callback_query(lambda c: c.data == "back_to_list")
async def back_to_list(callback: types.CallbackQuery):
    await show_tasks_inline(callback)
