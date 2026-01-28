# File: handlers/rating.py
import logging
from typing import List, Dict, Any

from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import check_rate_limit, get_studio_rating, check_existing_rating, save_rating, get_user, search_studios
from keyboards import get_rating_keyboard, get_studios_keyboard
from states import MainFlow
from models import CRITERIA, MIN_RATING, MAX_RATING
from decimal import Decimal

logger = logging.getLogger(__name__)

router = Router()


@router.message(MainFlow.searching_studio)
async def handle_search(message: Message, state: FSMContext, **data) -> None:
    """
    Обработчик ввода текста в состоянии поиска студии.
    """
    _ = data.get("_", lambda k, **kw: k)
    user_id = message.from_user.id

    logger.info("User %s entered search query: '%s'", user_id, message.text)

    query = message.text.strip()
    try:
        studios = await search_studios(query)
        logger.info("Found %d studios for query '%s'", len(studios), query)
    except Exception as e:
        logger.error("Search error for user %s: %s", user_id, e, exc_info=True)
        await message.answer(_("error"))
        return

    if not studios:
        await message.answer(_("no_studio_found"))
        return

    if len(studios) == 1:
        studio = studios[0]
        rating = await get_studio_rating(studio['id'])
        text = _("studio_found").format(
            id=studio['id'],
            short_name=studio['short_name'],
            name=studio['name'],
            avg=rating.get('avg_rating', 'N/A')
        )
        await message.answer(text)
        await start_rating(message, state, studio['id'], **data)
    else:
        keyboard = get_studios_keyboard(studios, translate_func=_)
        await message.answer(_("multiple_studios"), reply_markup=keyboard)
        await state.set_state(MainFlow.selecting_studio)


@router.callback_query(MainFlow.selecting_studio, lambda c: c.data.startswith("studio:"))
async def select_studio(call: CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)
    try:
        studio_id = int(call.data.split(":")[1])
        logger.info("User %s selected studio %s", call.from_user.id, studio_id)
        await start_rating(call, state, studio_id, **data)
        await call.answer()
    except (ValueError, IndexError) as e:
        logger.warning("Invalid studio callback from user %s: %s", call.from_user.id, e)
        await call.answer(_("error"), show_alert=True)


async def start_rating(sender: Message | CallbackQuery, state: FSMContext, studio_id: int, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)
    user_id = sender.from_user.id

    user = await get_user(user_id)
    if user and user.get('banned', False):
        await _send_or_edit(sender, _("banned_message"))
        return

    if not await check_rate_limit(user_id):
        await _send_or_edit(sender, _("rate_limit"))
        return

    if await check_existing_rating(user_id, studio_id):
        await _send_or_edit(sender, _("already_rated"))
        return

    await state.update_data(
        studio_id=studio_id,
        ratings={},
        skipped=[],
        current_index=0,
        current_rating=0
    )
    await state.set_state(MainFlow.rating_criterion)
    await show_current_criterion(sender, state, **data)


async def show_current_criterion(sender: Message | CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)

    state_data = await state.get_data()
    idx = state_data.get("current_index", 0)

    if idx >= len(CRITERIA):
        await state.set_state(MainFlow.verification)
        msg = sender if isinstance(sender, Message) else sender.message
        await msg.answer(_("verification_prompt"))
        return

    criterion = CRITERIA[idx]
    current_val = state_data.get("current_rating", 0)

    # Получаем локализованные строки
    title = _(criterion.title_key) if hasattr(criterion, 'title_key') else criterion.title
    description = _(criterion.description_key) if hasattr(criterion, 'description_key') else criterion.description

    text = (
        f"{_('rating_instruction')}\n\n"
        f"{_('criterion').format(num=idx + 1, total=len(CRITERIA))}\n"
        f"<b>{title}</b>\n"
        f"{description}\n\n"
        f"{_('current_rating').format(val=current_val)}"
    )

    # ← Передаём функцию перевода в клавиатуру оценок
    keyboard = get_rating_keyboard(current_val, translate_func=_)

    await _send_or_edit(sender, text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data.startswith("set:"))
async def set_rating(call: CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)
    try:
        value = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        await call.answer(_("error"), show_alert=True)
        return

    await state.update_data(current_rating=value)
    await show_current_criterion(call, state, **data)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "confirm")
async def confirm_rating(call: CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)

    state_data = await state.get_data()
    idx = state_data["current_index"]
    criterion = CRITERIA[idx]
    rating = state_data["current_rating"]

    if rating < MIN_RATING or rating > MAX_RATING:
        await call.answer(_("error"), show_alert=True)
        return

    ratings = state_data.get("ratings", {})
    ratings[criterion.field] = Decimal(str(rating))

    await state.update_data(
        ratings=ratings,
        current_index=idx + 1,
        current_rating=0
    )
    await show_current_criterion(call, state, **data)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "skip")
async def skip_rating(call: CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)

    state_data = await state.get_data()
    idx = state_data["current_index"]
    criterion = CRITERIA[idx]
    skipped = state_data.get("skipped", [])
    skipped.append(criterion.field)

    await state.update_data(
        skipped=skipped,
        current_index=idx + 1,
        current_rating=0
    )
    await show_current_criterion(call, state, **data)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "cancel")
async def cancel_rating(call: CallbackQuery, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)
    await state.clear()
    await call.message.edit_text(_("rating_canceled"))
    await call.answer()


@router.message(MainFlow.verification)
async def handle_verification(message: Message, state: FSMContext, **data) -> None:
    _ = data.get("_", lambda k, **kw: k)

    verified_prints = message.text.strip()
    if not verified_prints:
        await message.answer(_("verification_prompt"))
        return

    state_data = await state.get_data()
    studio_id = state_data["studio_id"]
    ratings = state_data["ratings"]
    skipped = state_data["skipped"]

    try:
        await save_rating(
            message.from_user.id,
            studio_id,
            ratings,
            skipped,
            verified_prints
        )
        await message.answer(_("rating_saved"))
    except Exception as e:
        logger.error("Save rating failed for user %s: %s", message.from_user.id, e, exc_info=True)
        await message.answer(_("error"))

    await state.clear()


# ────────────────────────────────────────────────
# Вспомогательная функция
# ────────────────────────────────────────────────

async def _send_or_edit(
    sender: Message | CallbackQuery,
    text: str,
    reply_markup=None,
    parse_mode=None,
    **kwargs
) -> None:
    if isinstance(sender, Message):
        await sender.answer(text, reply_markup=reply_markup, parse_mode=parse_mode, **kwargs)
    else:
        await sender.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode, **kwargs)
