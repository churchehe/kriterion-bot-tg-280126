# handlers/commands.py
import logging
from typing import Any

from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from handlers.rating import start_rating
from database import get_user, create_user, update_user, get_studio, ban_user, ignore_user_ratings
from keyboards import get_language_keyboard
from states import MainFlow

logger = logging.getLogger(__name__)

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, **data: dict[str, Any]) -> None:
    """
    Обработчик команды /start.
    Поддерживает deep linking вида /start studio_123.
    Для всех пользователей (новых и существующих) устанавливает состояние поиска.
    """
    _ = data.get("_", lambda k, **kw: k)
    user_id = message.from_user.id

    logger.info("User %s started bot (text: %s)", user_id, message.text)

    user = await get_user(user_id)

    # Deep linking: t.me/bot?start=studio_123
    params = message.text.split()[1:] if len(message.text.split()) > 1 else []
    if params and params[0].startswith("studio_"):
        try:
            studio_id = int(params[0].split("_")[1])
            studio = await get_studio(studio_id)
            if studio:
                await state.update_data(studio_id=studio_id)
                await start_rating(message, state, studio_id, **data)
                await message.answer(
                    _("deep_link_start").format(name=studio["name"])
                )
                logger.info("Deep link processed for user %s to studio %s", user_id, studio_id)
                return
        except (ValueError, IndexError, KeyError) as e:
            logger.warning("Invalid deep link from user %s: %s", user_id, e)

    # Общая логика приветствия
    if not user:
        # Новый пользователь
        await message.answer(_("start_welcome"))
        lang = data.get("locale", "en")
        prompt = "Choose language:" if lang == "en" else "Выберите язык:"
        await message.answer(prompt, reply_markup=get_language_keyboard())
        await state.set_state(MainFlow.searching_studio)
        logger.info("New user %s prompted for language selection", user_id)
    else:
        # Возвращающийся пользователь
        if user.get("banned", False):
            await message.answer(_("banned_message"))
            logger.warning("Banned user %s attempted to use bot", user_id)
            return

        await state.update_data(lang=user["lang"])
        await state.set_state(MainFlow.searching_studio)  # ← Ключевой фикс: режим поиска для всех

        await message.answer(_("start_welcome"))
        logger.info(
            "Returning user %s welcomed and set to searching_studio (lang: %s)",
            user_id, user["lang"]
        )


@router.callback_query(lambda c: c.data.startswith("lang:"))
async def set_language(call: CallbackQuery, state: FSMContext, **data: dict[str, Any]) -> None:
    """
    Обработчик выбора языка через inline-кнопки.
    После выбора сразу переводит в режим поиска.
    """
    _ = data.get("_", lambda k, **kw: k)

    try:
        lang = call.data.split(":")[1]
        user_id = call.from_user.id

        logger.info("User %s selected language: %s", user_id, lang)

        user = await get_user(user_id)
        if not user:
            await create_user(user_id, lang=lang)
            logger.info("Created new user %s with lang=%s", user_id, lang)
        else:
            await update_user(user_id, lang=lang)
            logger.debug("Updated language for existing user %s to %s", user_id, lang)

        await state.update_data(lang=lang)
        await state.set_state(MainFlow.searching_studio)

        await call.message.edit_text(_("start_welcome"))
        await call.answer()

        logger.info("User %s language set to %s and switched to searching_studio", user_id, lang)

    except (IndexError, ValueError) as e:
        logger.error("Invalid language callback from user %s: %s", call.from_user.id, e)
        await call.answer(_("error"), show_alert=True)


@router.message(Command("language"))
async def cmd_language(message: Message, **data: dict[str, Any]) -> None:
    """Команда /language — показывает выбор языка."""
    _ = data.get("_", lambda k, **kw: k)
    await message.answer(
        _("language_change"),
        reply_markup=get_language_keyboard()
    )
    logger.info("User %s requested language change", message.from_user.id)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, **data: dict[str, Any]) -> None:
    """Команда /cancel — сбрасывает состояние."""
    _ = data.get("_", lambda k, **kw: k)
    current_state = await state.get_state()
    if current_state:
        await state.clear()
        await message.answer(_("rating_canceled"))
        logger.info("User %s canceled state (was: %s)", message.from_user.id, current_state)
    else:
        await message.answer("Нечего отменять.")


@router.message(Command("ban"))
async def cmd_ban(message: Message, **data: dict[str, Any]) -> None:
    """Команда /ban <user_id> — бан пользователя (для админа)."""
    _ = data.get("_", lambda k, **kw: k)
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ban_usage"))
        return

    try:
        target_id = int(parts[1])
    except ValueError:
        await message.answer(_("error"))
        return

    if await ban_user(message.from_user.id, target_id):
        await message.answer(_("user_banned").format(id=target_id))
        logger.warning("Admin %s banned user %s", message.from_user.id, target_id)
    else:
        await message.answer(_("not_admin"))
        logger.info("User %s attempted /ban but is not admin", message.from_user.id)


@router.message(Command("unban"))
async def cmd_unban(message: Message, **data: dict[str, Any]) -> None:
    """Команда /unban <user_id> — разбан пользователя."""
    _ = data.get("_", lambda k, **kw: k)
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ban_usage"))
        return

    try:
        target_id = int(parts[1])
    except ValueError:
        await message.answer(_("error"))
        return

    if await ban_user(message.from_user.id, target_id, ban=False):
        await message.answer(_("user_unbanned").format(id=target_id))
        logger.info("Admin %s unbanned user %s", message.from_user.id, target_id)
    else:
        await message.answer(_("not_admin"))


@router.message(Command("ignore"))
async def cmd_ignore(message: Message, **data: dict[str, Any]) -> None:
    """Команда /ignore <user_id> — игнорировать оценки пользователя."""
    _ = data.get("_", lambda k, **kw: k)
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ignore_usage"))
        return

    try:
        target_id = int(parts[1])
    except ValueError:
        await message.answer(_("error"))
        return

    if await ignore_user_ratings(message.from_user.id, target_id):
        await message.answer(_("user_ignored").format(id=target_id))
        logger.warning("Admin %s ignored ratings of user %s", message.from_user.id, target_id)
    else:
        await message.answer(_("not_admin"))


@router.message(Command("unignore"))
async def cmd_unignore(message: Message, **data: dict[str, Any]) -> None:
    """Команда /unignore <user_id> — перестать игнорировать оценки."""
    _ = data.get("_", lambda k, **kw: k)
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(_("ignore_usage"))
        return

    try:
        target_id = int(parts[1])
    except ValueError:
        await message.answer(_("error"))
        return

    if await ignore_user_ratings(message.from_user.id, target_id, ignore=False):
        await message.answer(_("user_unignored").format(id=target_id))
        logger.info("Admin %s unignored ratings of user %s", message.from_user.id, target_id)
    else:
        await message.answer(_("not_admin"))
