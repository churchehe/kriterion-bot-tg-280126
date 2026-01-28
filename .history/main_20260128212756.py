# main.py
import asyncio
import logging
import signal
import sys
from pathlib import Path

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramConflictError

from bot import dp, bot
from handlers.commands import router as commands_router
from handlers.rating import router as rating_router
from database import supabase  # предполагаем, что supabase клиент доступен

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ]
)
logger = logging.getLogger(__name__)

# Подключаем роутеры
dp.include_router(commands_router)
dp.include_router(rating_router)

async def health_check():
    """Простая проверка подключения к Supabase"""
    try:
        result = supabase.table("users").select("count(*)", count="exact").execute()
        logger.info("Supabase health check OK. Users count: %s", result.count)
    except Exception as e:
        logger.critical("Supabase health check failed: %s", e)
        raise

async def main():
    logger.info("Bot starting...")

    # Проверка Supabase перед запуском
    await health_check()

    try:
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query"],  # только нужные типы обновлений
            drop_pending_updates=True,                      # игнорируем накопившиеся обновления
        )
    except TelegramConflictError:
        logger.critical("Another instance is already running. Exiting.")
        sys.exit(1)
    except TelegramAPIError as e:
        logger.error("Telegram API error: %s", e)
    except Exception as e:
        logger.exception("Unexpected error during polling: %s", e)
    finally:
        logger.info("Shutting down...")
        await bot.session.close()
        await dp.storage.close()

def handle_shutdown(sig=None, frame=None):
    logger.warning("Received shutdown signal (%s). Stopping...", sig)
    asyncio.get_event_loop().stop()

if __name__ == "__main__":
    # Graceful shutdown
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.critical("Fatal error: %s", e)
        sys.exit(1)
