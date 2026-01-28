# i18n_middleware.py
import yaml
from pathlib import Path
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

class YamlI18nMiddleware(BaseMiddleware):
    def __init__(self):
        self.translations: Dict[str, Dict[str, str]] = {}
        self.default_locale = "en"

        locales_dir = Path.cwd() / "locales"
        if not locales_dir.exists():
            print(f"Locales directory not found: {locales_dir}")
            return

        for file_path in locales_dir.glob("*.yaml"):
            locale = file_path.stem  # en, ru, zh, es
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if isinstance(data, dict):
                        self.translations[locale] = data
                        print(f"Loaded translations for '{locale}' from {file_path.name}")
                    else:
                        print(f"Invalid YAML in {file_path.name}: not a dict")
            except Exception as e:
                print(f"Error loading {file_path.name}: {e}")

        print(f"Loaded locales: {list(self.translations.keys())}")

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Получаем язык пользователя (из состояния, БД, языка TG или дефолт)
        # Здесь простой пример — можно улучшить позже
        user_locale = data.get("locale") or self.default_locale

        # Функция перевода, которую будем класть в data["_"]
        def translate(key: str, **kwargs) -> str:
            locale_dict = self.translations.get(user_locale, self.translations.get(self.default_locale, {}))
            text = locale_dict.get(key, key)  # fallback на ключ, если не нашли
            try:
                return text.format(**kwargs)
            except KeyError:
                return text  # если форматирование сломалось — просто текст

        data["_"] = translate
        data["locale"] = user_locale  # для дальнейшего использования

        return await handler(event, data)
