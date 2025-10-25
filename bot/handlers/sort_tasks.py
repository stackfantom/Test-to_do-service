# handlers/sort_tasks.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup
from api import list_tasks
from handlers.utils import (
    require_token,
    status_sort_kb,
    category_sort_kb,
    deadline_sort_kb_multiple,
    show_tasks_inline
)
from keyboards.menu import sort_menu
from datetime import datetime

router = Router()


async def get_tasks(callback: types.CallbackQuery):
    """Возвращает список задач пользователя, если есть токен"""
    token = await require_token(callback)
    if not token:
        return None, None
    tasks = await list_tasks(callback.from_user.id, token)
    return tasks, token


# --- Главное меню сортировки ---
@router.callback_query(lambda c: c.data.startswith("sort:"))
async def handle_sort_menu(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":")[1]
    data = await state.get_data()
    selected_status = data.get("sort_status", [])
    selected_deadline = data.get("sort_deadline", [])
    selected_category = data.get("sort_category", [])

    tasks, _ = await get_tasks(callback)
    if tasks is None:
        return

    if action == "status":
        await callback.message.edit_text("Выберите статусы:", reply_markup=status_sort_kb(selected_status))

    elif action == "deadline":
        kb = await deadline_sort_kb_multiple(tasks, selected_deadline, back_callback="menu:sort")
        await callback.message.edit_text("Выберите дедлайны:", reply_markup=kb)

    elif action == "category":
        categories = sorted({t.get("category") for t in tasks if t.get("category")})
        await callback.message.edit_text("Выберите категории:", reply_markup=category_sort_kb(categories, selected_category))

    elif action == "apply":
        filtered_tasks = tasks

        # Фильтрация по статусу
        if selected_status:
            filtered_tasks = [t for t in filtered_tasks if t.get("status") in selected_status]

        # Фильтрация по категории
        if selected_category:
            filtered_tasks = [t for t in filtered_tasks if t.get("category") in selected_category]

        # Фильтрация по дедлайну
        if selected_deadline:
            nearest = "nearest" in selected_deadline
            custom_dates = [d for d in selected_deadline if d != "nearest"]

            def match_deadline(task):
                dl = task.get("deadline")
                if not dl:
                    return False
                dl_str = datetime.fromisoformat(dl).strftime("%d-%m-%Y")
                if nearest and not custom_dates:
                    return True
                return dl_str in custom_dates

            filtered_tasks = [t for t in filtered_tasks if match_deadline(t)]

        if not filtered_tasks:
            await callback.message.edit_text("Задачи не найдены по выбранным фильтрам.", reply_markup=sort_menu())
        else:
            await show_tasks_inline(callback, filtered_tasks)

    else:
        await callback.message.answer("Неизвестное действие.")

    await callback.answer()


# --- Выбор статуса ---
@router.callback_query(lambda c: c.data.startswith("set:status:"))
async def set_status(callback: types.CallbackQuery, state: FSMContext):
    status = callback.data.split(":")[2]
    data = await state.get_data()
    selected = data.get("sort_status", [])
    selected = [s for s in selected if s != status] if status in selected else selected + [status]
    await state.update_data(sort_status=selected)
    await callback.message.edit_text("Выберите статусы:", reply_markup=status_sort_kb(selected))
    await callback.answer()


# --- Выбор категории ---
@router.callback_query(lambda c: c.data.startswith("set:category:"))
async def set_category(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[2]
    data = await state.get_data()
    selected = data.get("sort_category", [])
    selected = [c for c in selected if c != category] if category in selected else selected + [category]
    await state.update_data(sort_category=selected)

    tasks, _ = await get_tasks(callback)
    if tasks is None:
        return
    categories = sorted({t.get("category") for t in tasks if t.get("category")})
    await callback.message.edit_text("Выберите категории:", reply_markup=category_sort_kb(categories, selected))
    await callback.answer()


# --- Выбор дедлайнов (множественный) ---
@router.callback_query(lambda c: c.data.startswith("set:deadline:"))
async def set_deadline_multiple(callback: types.CallbackQuery, state: FSMContext):
    date = callback.data.split(":")[2]  # DD-MM-YYYY или 'nearest'
    data = await state.get_data()
    selected = data.get("sort_deadline", [])
    selected = [d for d in selected if d != date] if date in selected else selected + [date]
    await state.update_data(sort_deadline=selected)

    tasks, _ = await get_tasks(callback)
    if tasks is None:
        return
    kb = await deadline_sort_kb_multiple(tasks, selected, back_callback="menu:sort")
    await callback.message.edit_text("Выберите дедлайны:", reply_markup=kb)
    await callback.answer()
