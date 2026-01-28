# i18n_middleware.py
import logging
from pathlib import Path
from typing import Callable, Dict, Any, Awaitable, Optional

import yaml
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from aiogram.fsm.context import FSMContext

from database import get_user  # предполагается, что функция get_user существует

logger = logging.getLogger(__name__)

class YamlI18nMiddleware(BaseMiddleware):
    """
    Middleware для обработки переводов на основе YAML-файлов.
    
    Загружает переводы из файлов вида locales/*.yaml при инициализации.
    Язык пользователя берётся из FSM-состояния (ключ "lang"), 
    при отсутствии — из базы данных (users.lang), 
    в крайнем случае — default_locale.
    """
    
    def __init__(self, default_locale: str = "en"):
        self.translations: Dict[str, Dict[str, str]] = {}
        self.default_locale = default_locale

        locales_dir = Path.cwd() / "locales"
        if not locales_dir.is_dir():
            logger.error("Locales directory not found: %s", locales_dir)
            return

        loaded_count = 0
        for file_path in locales_dir.glob("*.yaml"):
            locale = file_path.stem
            try:
                with file_path.open("r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if isinstance(data, dict):
                        self.translations[locale] = data
                        loaded_count += 1
                        logger.debug("Loaded translations for '%s' from %s", locale, file_path.name)
                    else:
                        logger.warning("Invalid YAML in %s: not a dictionary", file_path.name)
            except Exception as e:
                logger.error("Failed to load %s: %s", file_path.name, e, exc_info=True)

        logger.info("Loaded %d locale(s): %s", loaded_count, sorted(self.translations.keys()))

        if loaded_count == 0:
            logger.warning("No translation files loaded. Bot will use only keys.")

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        """
        Основной метод middleware.
        Определяет язык пользователя и добавляет функцию перевода в data["_"].
        """
        user_locale = await self._get_user_locale(event, data)

        def translate(key: str, **kwargs) -> str:
            """
            Функция перевода, доступная в хендлерах как data["_"].
            """
            locale_dict = self.translations.get(
                user_locale,
                self.translations.get(self.default_locale, {})
            )
            text = locale_dict.get(key, key)  # fallback на ключ
            try:
                return text.format(**kwargs)
            except (KeyError, ValueError):
                logger.debug("Format error for key '%s' in locale '%s'", key, user_locale)
                return text

        data["_"] = translate
        data["locale"] = user_locale

        return await handler(event, data)

    async def _get_user_locale(self, event: TelegramObject, data: Dict[str, Any]) -> str:
        """
        Определяет текущий язык пользователя по приоритетам:
        1. FSM-состояние (data["state"] → state.get_data()["lang"])
        2. База данных (users.lang)
        3. default_locale
        """
        # 1. Пробуем взять из FSM-состояния
        state: Optional[FSMContext] = data.get("state")
        if state:
            try:
                state_data = await state.get_data()
                lang = state_data.get("lang")
                if lang and lang in self.translations:
                    return lang
            except Exception as e:
                logger.warning("Failed to read FSM data for user %s: %s", event.from_user.id, e)

        # 2. Пробуем взять из базы
        if hasattr(event, "from_user") and event.from_user:
            user_id = event.from_user.id
            user = await get_user(user_id)
            if user and user.get("lang") in self.translations:
                return user["lang"]

        # 3. Fallback
        return self.default_locale
