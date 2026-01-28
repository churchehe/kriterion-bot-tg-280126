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
from database import supabase  # клиент Supabase должен быть доступен

# Настройка логирования (консоль + файл)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8", mode="a"),
    ]
)
logger = logging.getLogger(__name__)

# Подключение роутеров
dp.include_router(commands_router)
dp.include_router(rating_router)

async def health_check():
    """
    Проверка доступности Supabase.
    Запрашивает количество строк в таблице users без загрузки данных.
    """
    try:
        # Правильный синтаксис: count="exact" + select("*") + limit(0)
        result = supabase.table("users").select("*", count="exact").limit(0).execute()
        
        count = result.count if hasattr(result, "count") else None
        logger.info("Supabase подключение успешно. В таблице users: %s строк", 
                    count if count is not None else "неизвестно")
    except Exception as e:
        logger.critical("Ошибка подключения к Supabase: %s", str(e), exc_info=True)
        # В продакшене можно добавить retry или graceful fallback, но для старта поднимаем ошибку
        raise RuntimeError("Supabase недоступен") from e


async def main():
    logger.info("Запуск бота...")

    # Проверка Supabase перед стартом polling
    await health_check()

    try:
        logger.info("Запуск polling...")
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query"],  # только нужные типы
            drop_pending_updates=True,                      # очищаем очередь при старте
            polling_timeout=30,                             # таймаут на запрос
        )
    except TelegramConflictError:
        logger.critical("Конфликт: другая копия бота уже запущена. Завершаем работу.")
        sys.exit(1)
    except TelegramAPIError as e:
        logger.error("Ошибка Telegram API: %s", e)
    except asyncio.CancelledError:
        logger.info("Polling прерван (shutdown).")
    except Exception as e:
        logger.exception("Неожиданная ошибка во время polling: %s", e)
    finally:
        logger.info("Остановка бота...")
        try:
            await bot.session.close()
        except Exception as e:
            logger.warning("Ошибка при закрытии сессии Bot: %s", e)
        try:
            await dp.storage.close()
        except Exception as e:
            logger.warning("Ошибка при закрытии хранилища FSM: %s", e)


def handle_shutdown(sig, frame):
    """Обработчик сигналов завершения (Ctrl+C, SIGTERM)"""
    logger.warning("Получен сигнал завершения (%s). Останавливаем бота...", sig)
    asyncio.get_event_loop().stop()


if __name__ == "__main__":
    # Регистрируем обработчики graceful shutdown
    signal.signal(signal.SIGINT, handle_shutdown)   # Ctrl+C
    signal.signal(signal.SIGTERM, handle_shutdown)  # kill / systemd stop

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем (KeyboardInterrupt)")
    except Exception as e:
        logger.critical("Критическая ошибка при запуске: %s", e, exc_info=True)
        sys.exit(1)
    finally:
        logger.info("Процесс завершён.")
