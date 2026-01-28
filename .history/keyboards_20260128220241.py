# File: keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import Callable, List, Dict

def get_language_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора языка (названия языков не переводятся)."""
    buttons = [
        [InlineKeyboardButton(text="English", callback_data="lang:en")],
        [InlineKeyboardButton(text="Русский", callback_data="lang:ru")],
        [InlineKeyboardButton(text="中文", callback_data="lang:zh")],
        [InlineKeyboardButton(text="Español", callback_data="lang:es")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_rating_keyboard(
    current: int = 0,
    translate_func: Callable[[str], str] = None
) -> InlineKeyboardMarkup:
    """
    Клавиатура выбора оценки (1–5).
    translate_func — функция перевода (data["_"]).
    """
    if translate_func is None:
        translate_func = lambda k: k  # fallback на ключ

    buttons = []
    for i in range(1, 6):
        text = f"{i} ⭐" if i == current else str(i)
        buttons.append(InlineKeyboardButton(text=text, callback_data=f"set:{i}"))

    second_row = [
        InlineKeyboardButton(text=translate_func("skip"), callback_data="skip"),
        InlineKeyboardButton(text=translate_func("confirm"), callback_data="confirm"),
        InlineKeyboardButton(text=translate_func("cancel"), callback_data="cancel"),
    ]

    return InlineKeyboardMarkup(inline_keyboard=[buttons, second_row])


def get_studios_keyboard(
    studios: List[Dict],
    translate_func: Callable[[str], str]
) -> InlineKeyboardMarkup:
    """
    Клавиатура выбора студии при множественном результате.
    """
    buttons = []
    for s in studios:
        name = s.get('name', 'Неизвестно')
        text = translate_func("select_studio").format(name=name)
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"studio:{s['id']}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
