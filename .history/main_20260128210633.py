# File: main.py
import asyncio
from bot import dp, bot
from handlers.commands import router as commands_router
from handlers.rating import router as rating_router


dp.include_router(commands_router)
dp.include_router(rating_router)

import warnings

warnings.filterwarnings(
    "ignore",
    category=UserWarning,
    message=r'Field "model_custom_emoji_id" in UniqueGiftColors has conflict with protected namespace "model_".*'
)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
