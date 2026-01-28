# File: handlers/commands.py
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.i18n import gettext as _
from database import get_user, create_user, update_user, search_studios, get_studio, ban_user, ignore_user_ratings
from keyboards import get_language_keyboard
from states import MainFlow

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    user_id = message.from_user.id
    user = await get_user(user_id)
    params = message.text.split()[1:] if len(message.text.split()) > 1 else []
    if params and params[0].startswith("studio_"):
        studio_id = int(params[0].split("_")[1])
        studio = await get_studio(studio_id)
        if studio:
            await state.update_data(studio_id=studio_id)
            await start_rating(message, state, studio_id)
            await message.answer(_('deep_link_start').format(name=studio['name']))
            return

    if not user:
        await message.answer(_("start_welcome"))
        await message.answer("Choose language:", reply_markup=get_language_keyboard())
        await state.set_state(MainFlow.searching_studio)
    else:
        if user.get('banned', False):
            await message.answer(_("banned_message"))
            return
        await state.update_data(lang=user['lang'])
        await message.answer(_("start_welcome"))

@router.callback_query(lambda c: c.data.startswith("lang:"))
async def set_language(call: CallbackQuery, state: FSMContext):
    lang = call.data.split(":")[1]
    user_id = call.from_user.id
    user = await get_user(user_id)
    if not user:
        await create_user(user_id, lang=lang)
    else:
        await update_user(user_id, lang=lang)
    await state.update_data(lang=lang)
    await call.message.edit_text(_("start_welcome"))
    await call.answer()

@router.message(Command("language"))
async def cmd_language(message: Message):
    await message.answer(_("language_change"), reply_markup=get_language_keyboard())

@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(_("rating_canceled"))

@router.message(Command("ban"))
async def cmd_ban(message: Message):
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ban_usage"))
        return
    target_id = int(parts[1])
    if await ban_user(message.from_user.id, target_id):
        await message.answer(_("user_banned").format(id=target_id))
    else:
        await message.answer(_("not_admin"))

@router.message(Command("unban"))
async def cmd_unban(message: Message):
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ban_usage"))  # Reuse
        return
    target_id = int(parts[1])
    if await ban_user(message.from_user.id, target_id, ban=False):
        await message.answer(_("user_unbanned").format(id=target_id))
    else:
        await message.answer(_("not_admin"))

@router.message(Command("ignore"))
async def cmd_ignore(message: Message):
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ignore_usage"))
        return
    target_id = int(parts[1])
    if await ignore_user_ratings(message.from_user.id, target_id):
        await message.answer(_("user_ignored").format(id=target_id))
    else:
        await message.answer(_("not_admin"))

@router.message(Command("unignore"))
async def cmd_unignore(message: Message):
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ignore_usage"))  # Reuse
        return
    target_id = int(parts[1])
    if await ignore_user_ratings(message.from_user.id, target_id, ignore=False):
        await message.answer(_("user_unignored").format(id=target_id))
    else:
        await message.answer(_("not_admin"))
