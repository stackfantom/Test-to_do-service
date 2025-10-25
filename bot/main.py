import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.bot import DefaultBotProperties

from config import BOT_TOKEN
from handlers import router
from bot_tokens import init_pool

# ----------------------------
# Настройка логирования
# ----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ----------------------------
# Основная асинхронная функция
# ----------------------------
async def main():
    logger.info("=== Запуск бота ===")
    
    # Инициализация пула токенов (PostgreSQL)
    await init_pool()

    # Создаем бот и диспетчер
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher()
    dp.include_router(router)


    try:
        logger.info("Начинаем ")
        await asyncio.gather(
            dp.start_polling(bot),
        )
    except Exception as e:
        logger.exception("Ошибка при работе бота: %s", e)
    finally:
        logger.info("Закрываем сессию бота...")
        await bot.session.close()
        logger.info("=== Бот завершил работу ===")

# ----------------------------
# Точка входа
# ----------------------------
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен вручную (Ctrl+C)")
