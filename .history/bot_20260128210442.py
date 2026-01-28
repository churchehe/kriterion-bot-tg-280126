# File: bot.py
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.i18n import I18n, FSMI18nMiddleware
from pathlib import Path
import os
from aiogram.utils.i18n import I18n, FSMI18nMiddleware
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)

bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

i18n = I18n(path=Path(__file__).parent / "locales", default_locale="en", domain="messages")
dp.middleware.setup(FSMI18nMiddleware(i18n))
