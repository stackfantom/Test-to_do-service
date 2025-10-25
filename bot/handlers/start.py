from aiogram import types, Router
from aiogram.filters import CommandStart
import logging
from bot_tokens import get_or_create_token
from keyboards.menu import main_menu

router = Router()

@router.message(CommandStart())
async def start_handler(message: types.Message):
    telegram_id = message.from_user.id

    # --- Извлекаем параметр после /start ---
    start_param = None
    if message.text:
        parts = message.text.split(maxsplit=1)
        if len(parts) > 1:
            start_param = parts[1].strip().lower()

    logging.info(f"Start param: {start_param}")

    # --- Если параметр "user" — выдаем токен ---
    if start_param == "user":
        token = await get_or_create_token(telegram_id)
        await message.answer(
            f"🔐 Ваш токен для входа: {token}\n"
            "Используйте его на сайте для привязки Telegram.",
        )
        return

    # --- Если параметров нет или другие значения — показываем меню ---
    await message.answer(
        "👋 Привет! Это главное меню:",
        reply_markup=main_menu()
    )
