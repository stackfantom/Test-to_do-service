from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from handlers.utils import require_token
from handlers.create_task import start_create_task
from handlers.show_tasks import show_tasks_inline
from handlers.sort_tasks import sort_menu
from keyboards.menu import main_menu

router = Router()

# ----------------------------
# Обработчик inline-меню
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("menu:"))
async def handle_menu_actions(callback: types.CallbackQuery, state: FSMContext):
    """Обрабатывает действия главного меню и меню сортировки."""
    token: str | None = await require_token(callback)
    if not token:
        return

    user_id: int = callback.from_user.id
    action: str = callback.data.split(":")[1]

    if action == "create":
        # FSM для создания задачи
        await start_create_task(callback, state)
    elif action == "list":
        # Показ задач пользователю
        await show_tasks_inline(callback)
    elif action == "sort":
        kb = sort_menu()
        await callback.message.edit_text("Меню сортировки:", reply_markup=kb)
    elif action == "main":
        kb = main_menu()
        await callback.message.edit_text("Главное меню:", reply_markup=kb)
    else:
        await callback.message.answer("❌ Неизвестное действие.")

    # Завершаем callback без лишнего всплывающего уведомления
    await callback.answer()
