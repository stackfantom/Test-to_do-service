from aiogram import Router, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from api import delete_task
from handlers.utils import require_token, show_tasks_inline

router = Router()


# ----------------------------
# Шаг 1: Подтверждение удаления
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("delete:"))
async def confirm_delete_task(callback: types.CallbackQuery):
    """Показываем кнопку подтверждения удаления задачи"""
    token = await require_token(callback)
    if not token:
        return

    task_id = int(callback.data.split(":")[1])

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Подтвердить удаление", callback_data=f"delete_confirm:{task_id}"),
                InlineKeyboardButton(text="❌ Отмена", callback_data=f"delete_cancel:{task_id}")
            ]
        ]
    )

    await callback.message.edit_text(f"⚠️ Вы действительно хотите удалить задачу {task_id}?", reply_markup=kb)
    await callback.answer()


# ----------------------------
# Шаг 2: Подтверждение удаления
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("delete_confirm:"))
async def delete_task_confirm(callback: types.CallbackQuery):
    """Удаляем задачу после подтверждения"""
    token = await require_token(callback)
    if not token:
        return

    task_id = int(callback.data.split(":")[1])
    result = await delete_task(task_id, token)

    if "error" in result:
        await callback.message.answer(f"❌ Не удалось удалить задачу: {result['error']}")
    else:
        await callback.message.answer(f"✅ Задача {task_id} успешно удалена.")

    # Показываем обновлённый список задач
    await show_tasks_inline(callback)
    await callback.answer()


# ----------------------------
# Шаг 3: Отмена удаления
# ----------------------------
@router.callback_query(lambda c: c.data.startswith("delete_cancel:"))
async def delete_task_cancel(callback: types.CallbackQuery):
    """Отмена удаления задачи"""
    task_id = int(callback.data.split(":")[1])
    await callback.message.edit_text(f"❌ Удаление задачи {task_id} отменено.")
    await callback.answer()
