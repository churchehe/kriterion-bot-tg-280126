# bot.py
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.i18n import I18n, FSMI18nMiddleware
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()
LOCALES_DIR = Path.cwd() / "locales"
bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher(storage=MemoryStorage())

i18n = I18n(
    path=LOCALES_DIR,
    default_locale="en",
    domain=""
)
# В bot.py после создания i18n
print("Доступные локали:", i18n.available_locales)
print("Пример перевода:", i18n.gettext("start_welcome", locale="ru"))
print("Пример перевода:", i18n.gettext("start_welcome", locale="en"))
# This is the correct place & way
dp.update.outer_middleware(FSMI18nMiddleware(i18n))

# ────────────────────────────────────────────────
# main.py remains almost the same
# just make sure you import dp and bot from bot.py
