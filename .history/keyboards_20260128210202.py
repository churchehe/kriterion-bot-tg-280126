# File: keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.i18n import gettext as _
from models import MIN_RATING, MAX_RATING

def get_language_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="English", callback_data="lang:en")],
        [InlineKeyboardButton(text="Русский", callback_data="lang:ru")],
        [InlineKeyboardButton(text="中文", callback_data="lang:zh")],
        [InlineKeyboardButton(text="Español", callback_data="lang:es")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_rating_keyboard(current: int = 0) -> InlineKeyboardMarkup:
    buttons = []
    for i in range(MIN_RATING, MAX_RATING + 1):
        text = f"{i} ⭐" if i == current else str(i)
        buttons.append(InlineKeyboardButton(text=text, callback_data=f"set:{i}"))
    second_row = [
        InlineKeyboardButton(text=_("skip"), callback_data="skip"),
        InlineKeyboardButton(text=_("confirm"), callback_data="confirm"),
        InlineKeyboardButton(text=_("cancel"), callback_data="cancel"),
    ]
    return InlineKeyboardMarkup(inline_keyboard=[buttons, second_row])

def get_studios_keyboard(studios: list) -> InlineKeyboardMarkup:
    buttons = [[InlineKeyboardButton(text=_(f"select_studio").format(name=s['name']), callback_data=f"studio:{s['id']}")] for s in studios]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
