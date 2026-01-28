# File: bot.py
import logging
from pathlib import Path
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.i18n import I18n, FSMI18nMiddleware   # ← pay attention to import

load_dotenv()

logging.basicConfig(level=logging.INFO)

bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Create I18n instance
i18n = I18n(
    path=Path(__file__).parent / "locales",
    default_locale="en",
    domain="messages"   # usually matches the .mo file name without extension
)

# Register i18n middleware on the dispatcher (root router)
# FSMI18nMiddleware is usually the best choice for FSM-based bots
dp.update.outer_middleware(FSMI18nMiddleware(i18n))
#               ^^^^^^^^^^^^^^^ ─────────────── important

# Alternative (more explicit, same effect):
# @dp.update.outer_middleware()
# async def i18n_middleware(handler, event, data):
#     # custom logic if needed
#     return await handler(event, data)
