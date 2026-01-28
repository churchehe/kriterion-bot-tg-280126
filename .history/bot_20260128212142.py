# bot.py
import os
from pathlib import Path

from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from i18n_middleware import YamlI18nMiddleware

load_dotenv()

# ────────────────────────────────────────────────
# Инициализация бота и диспетчера

token = os.getenv("TELEGRAM_BOT_TOKEN")
if not token:
    raise ValueError("TELEGRAM_BOT_TOKEN not found in .env file")

bot = Bot(token=token)
dp = Dispatcher(storage=MemoryStorage())

# ────────────────────────────────────────────────
# Подключение middleware для переводов (YAML)

yaml_middleware = YamlI18nMiddleware()

# Рекомендуется применять middleware на конкретные типы событий
# (более эффективно и предсказуемо, чем на update.outer)
dp.message.middleware(yaml_middleware)
dp.callback_query.middleware(yaml_middleware)

# Если хотите middleware на все события (update), можно оставить:
# dp.update.outer_middleware(yaml_middleware)

# ────────────────────────────────────────────────
# Отладочная информация (можно удалить после успешного запуска)

print(f"Locales directory: {Path.cwd() / 'locales'}")
print("Middleware initialized. Translations should be loaded by YamlI18nMiddleware.")
