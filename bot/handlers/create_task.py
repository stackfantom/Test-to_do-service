from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from datetime import datetime
from api import create_task
from keyboards.service import cancel_keyboard, create_edit_field_kb, status_kb, skip_keyboard
from keyboards.menu import main_menu
from handlers.utils import parse_deadline
from bot_tokens import get_token

router = Router()


class TaskCreation(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_status = State()
    waiting_for_category = State()
    waiting_for_deadline = State()
    confirmation = State()
    editing_field = State()


# ----------------------------
# Утилиты
# ----------------------------
def format_summary(data: dict) -> str:
    """Формирует текст превью задачи для подтверждения"""
    lines = []
    for k, v in data.items():
        if k != "editing_field":
            if k == "deadline" and isinstance(v, datetime):
                v = v.strftime("%d-%m-%Y")
            lines.append(f"{k.capitalize()}: {v if v else '-'}")
    return "\n".join(lines)


async def cancel_task(state: FSMContext, message_obj):
    """Отмена создания задачи"""
    await state.clear()
    await message_obj.edit_text("❌ Создание задачи отменено", reply_markup=main_menu())


# ----------------------------
# FSM: создание задачи
# ----------------------------
@router.callback_query(F.data == "start_create_task")
async def start_create_task(callback: CallbackQuery, state: FSMContext):
    """Старт процесса создания задачи"""
    await state.clear()
    await callback.message.answer(
        "🆕 Давайте создадим новую задачу.\n\nВведите заголовок задачи:",
        reply_markup=cancel_keyboard()
    )
    await state.set_state(TaskCreation.waiting_for_title)
    await callback.answer()


@router.message(TaskCreation.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    if message.text.lower() == "отмена":
        await cancel_task(state, message)
        return
    await state.update_data(title=message.text)
    await message.answer("💬 Введите описание задачи:")
    await state.set_state(TaskCreation.waiting_for_description)

@router.callback_query(lambda c: c.data == "cancel_task")
async def cancel_task_creation(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Создание задачи отменено", reply_markup=main_menu())
    await callback.answer()


@router.message(TaskCreation.waiting_for_description)
async def process_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("📊 Выберите статус задачи:", reply_markup=status_kb())
    await state.set_state(TaskCreation.waiting_for_status)


@router.callback_query(TaskCreation.waiting_for_status)
async def process_status(callback: CallbackQuery, state: FSMContext):
    status_map = {"status:todo": "todo", "status:in_progress": "in_progress", "status:done": "done"}
    status = status_map.get(callback.data)
    if not status:
        await callback.answer("⚠️ Выберите корректный статус")
        return
    await state.update_data(status=status)
    await callback.message.answer("🏷 Введите категорию задачи (можно пропустить):", reply_markup=skip_keyboard())
    await state.set_state(TaskCreation.waiting_for_category)
    await callback.answer()


@router.message(TaskCreation.waiting_for_category)
async def process_category(message: Message, state: FSMContext):
    text = message.text.strip()
    category = text if text.lower() != "пропустить" and text else None
    await state.update_data(category=category)
    await message.answer(
        "📅 Введите дедлайн задачи (DD-MM или DD-MM-YYYY, 'Пропустить' если отсутствует):",
        reply_markup=skip_keyboard()
    )
    await state.set_state(TaskCreation.waiting_for_deadline)


@router.message(TaskCreation.waiting_for_deadline)
async def process_deadline(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.lower() == "отмена":
        await cancel_task(state, message)
        return

    deadline = None
    if text.lower() not in ["пропустить", ""]:
        deadline = parse_deadline(text)
        if not deadline:
            await message.answer("⚠️ Некорректная или прошедшая дата. Попробуйте снова:", reply_markup=skip_keyboard())
            return
        deadline = deadline.replace(hour=23, minute=59, second=59)

    await state.update_data(deadline=deadline)
    data = await state.get_data()
    summary = format_summary(data)

    await message.answer(f"📋 Проверьте введенные данные:\n\n{summary}", reply_markup=create_edit_field_kb())
    await state.set_state(TaskCreation.confirmation)


@router.callback_query(TaskCreation.confirmation)
async def process_confirmation(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    action = callback.data

    if action == "create_edit:cancel":
        await cancel_task(state, callback.message)
        await callback.answer()
        return

    if action == "create_edit:confirm":
        token = await get_token(callback.from_user.id)
        if not token:
            await callback.message.answer("❌ У вас нет активного токена. Сначала авторизуйтесь.")
            await state.clear()
            await callback.message.answer("🏠 Главное меню:", reply_markup=main_menu())
            return

        deadline = data.get("deadline")
        if isinstance(deadline, datetime):
            deadline = deadline.replace(hour=23, minute=59, second=59)

        result = await create_task(
            user_id=callback.from_user.id,
            title=data.get("title"),
            description=data.get("description"),
            status=data.get("status"),
            category=data.get("category"),
            deadline=deadline,
            token=token
        )

        if "error" in result:
            await callback.message.edit_text(f"❌ Ошибка при создании задачи: {result['error']}")
        else:
            display_deadline = deadline.strftime("%d-%m-%Y") if deadline else "-"
            await callback.message.edit_text(
                f"✅ Задача успешно создана!\n\n"
                f"ID: {result.get('id')}\n"
                f"Title: {data.get('title')}\n"
                f"Description: {data.get('description')}\n"
                f"Status: {data.get('status')}\n"
                f"Category: {data.get('category') or '-'}\n"
                f"Deadline: {display_deadline}"
            )

        await state.clear()
        await callback.message.answer("🏠 Главное меню:", reply_markup=main_menu())
        await callback.answer()
        return

    if action.startswith("create_edit:"):
        field = action.split(":")[1]
        if field != "confirm":
            await state.update_data(editing_field=field)
            await callback.message.answer(f"✏️ Введите новое значение для {field}:", reply_markup=cancel_keyboard())
            await state.set_state(TaskCreation.editing_field)
            await callback.answer()


@router.message(TaskCreation.editing_field)
async def process_field_edit(message: Message, state: FSMContext):
    if message.text.lower() == "отмена":
        await cancel_task(state, message)
        return

    data = await state.get_data()
    field = data.get("editing_field")
    if not field:
        await message.answer("⚠️ Ошибка. Попробуйте снова.")
        return

    # Обновление значения поля
    if field == "status":
        valid_status = {"todo", "in_progress", "done"}
        if message.text.lower() not in valid_status:
            await message.answer("⚠️ Неверный статус. Выберите: todo, in_progress, done")
            return
        data[field] = message.text.lower()
    elif field == "deadline":
        text = message.text.strip()
        if text.lower() not in ["пропустить", ""]:
            deadline = parse_deadline(text)
            if not deadline:
                await message.answer("⚠️ Некорректная или прошедшая дата. Попробуйте снова:", reply_markup=skip_keyboard())
                return
            deadline = deadline.replace(hour=23, minute=59, second=59)
            data[field] = deadline
        else:
            data[field] = None
    else:
        data[field] = message.text

    data.pop("editing_field", None)
    await state.update_data(data)

    summary = format_summary(data)
    await message.answer(f"📋 Обновленные данные:\n\n{summary}", reply_markup=create_edit_field_kb())
    await state.set_state(TaskCreation.confirmation)
