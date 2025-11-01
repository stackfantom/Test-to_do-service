from aiogram import types, Router
from aiogram.filters import CommandStart
import logging
from bot_tokens import get_or_create_token
from keyboards.menu import main_menu
from config import BACKEND_URL

router = Router()

@router.message(CommandStart())
async def start_handler(message: types.Message):
    telegram_id = message.from_user.id
    start_param = None
    try:
        token = await get_or_create_token(telegram_id)
    except Exception as e:
        await message.answer(f"❌ Не удалось получить токен: {e}")
        return

    if message.text:
        parts = message.text.split(maxsplit=1)
        if len(parts) > 1:
            start_param = parts[1].strip().lower()

    if start_param == "user":
        await message.answer(
            f"🔐 Ваш токен для входа: {token}\n"
            "Используйте его на сайте для привязки Telegram."
        )
        return

    await message.answer(
        "👋 Привет! Это главное меню:",
        reply_markup=main_menu()
    )
