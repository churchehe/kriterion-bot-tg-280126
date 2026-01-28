# bot.py
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.i18n import I18n, FSMI18nMiddleware
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher(storage=MemoryStorage())

i18n = I18n(
    path=Path(__file__).parent / "locales",
    default_locale="en",
    domain="messages"
)

# This is the correct place & way
dp.update.outer_middleware(FSMI18nMiddleware(i18n))

# ────────────────────────────────────────────────
# main.py remains almost the same
# just make sure you import dp and bot from bot.py
