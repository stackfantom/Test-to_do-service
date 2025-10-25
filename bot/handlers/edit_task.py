from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
from api import get_task, update_task
from handlers.utils import require_token
from keyboards.service import edit_task_kb

router = Router()


# ----------------------------
# FSM для редактирования одного поля
# ----------------------------
class EditTaskForm(StatesGroup):
    field_value = State()


# ----------------------------
# Триггер редактирования
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("edit:"))
async def edit_task_menu(callback: types.CallbackQuery):
    """Открывает меню редактирования задачи"""
    token = await require_token(callback)
    if not token:
        return

    task_id = int(callback.data.split(":")[1])
    task = await get_task(callback.from_user.id, task_id, token)

    if not task or "error" in task:
        await callback.message.answer("❌ Задача не найдена или нет доступа.")
        await callback.answer()
        return

    await callback.message.edit_reply_markup(reply_markup=edit_task_kb(task_id))
    await callback.answer("Выберите поле для редактирования")


# ----------------------------
# Выбор поля для редактирования
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("edit_field:"))
async def choose_field(callback: types.CallbackQuery, state: FSMContext):
    """Обрабатывает выбор поля и устанавливает FSM, если нужно вводить текст"""
    token = await require_token(callback)
    if not token:
        return

    parts = callback.data.split(":")
    task_id = int(parts[1])
    field = parts[2]

    await state.update_data(edit_task_id=task_id, edit_field=field)

    if field == "status":
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=s, callback_data=f"update_status:{task_id}:{s}")]
                for s in ["todo", "in_progress", "done"]
            ]
        )
        await callback.message.answer("Выберите новый статус:", reply_markup=kb)
        await callback.answer()
        return

    await state.set_state(EditTaskForm.field_value)
    await callback.message.answer(f"Введите новое значение для {field}:")
    await callback.answer()


# ----------------------------
# Обновление статуса через кнопки
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("update_status:"))
async def update_status_callback(callback: types.CallbackQuery):
    token = await require_token(callback)
    if not token:
        return

    parts = callback.data.split(":")
    task_id = int(parts[1])
    new_status = parts[2]

    await update_task(task_id, {"status": new_status}, token)
    await callback.message.answer("✅ Статус обновлён.", reply_markup=edit_task_kb(task_id))
    await callback.answer()


# ----------------------------
# Обработка ввода текста для других полей
# ----------------------------
@router.message(EditTaskForm.field_value)
async def process_field_value(message: types.Message, state: FSMContext):
    """Обрабатывает текстовый ввод для выбранного поля"""
    data = await state.get_data()
    task_id = data["edit_task_id"]
    field = data["edit_field"]

    token = await require_token(message)
    if not token:
        return

    value = message.text.strip() if message.text.strip() != "-" else None

    # Проверка формата даты
    if field == "deadline" and value:
        try:
            datetime.fromisoformat(value)
        except ValueError:
            await message.answer("❌ Неверный формат даты. Используйте YYYY-MM-DD или '-' для пропуска.")
            return

    await update_task(task_id, {field: value}, token)
    await state.clear()
    await message.answer("✅ Поле обновлено.", reply_markup=edit_task_kb(task_id))


# ----------------------------
# Просмотр задачи с кнопками редактирования и удаления
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("view_task:"))
async def view_task_menu(callback: types.CallbackQuery):
    """Показывает текст задачи с кнопками редактирования и удаления"""
    token = await require_token(callback)
    if not token:
        return

    task_id = int(callback.data.split(":")[1])
    task = await get_task(callback.from_user.id, task_id, token)

    if not task or "error" in task:
        await callback.message.answer("❌ Задача не найдена.")
        await callback.answer()
        return

    text = (
        f"📌 <b>{task['title']}</b>\n"
        f"ID: {task['id']}\n"
        f"Описание: {task.get('description') or '-'}\n"
        f"Статус: {task.get('status') or '-'}\n"
        f"Категория: {task.get('category') or '-'}\n"
        f"Дедлайн: {task.get('deadline') or '-'}\n"
        f"Создано: {task['created_at']}\n"
        f"Обновлено: {task['updated_at']}"
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"edit:{task_id}"),
                InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete:{task_id}")
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад к списку", callback_data="back_to_list")
            ]
        ]
    )

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    await callback.answer()
