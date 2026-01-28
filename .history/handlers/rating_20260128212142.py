# File: handlers/rating.py
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database import check_rate_limit, get_studio_rating, check_existing_rating, save_rating, get_user, search_studios
from keyboards import get_rating_keyboard, get_studios_keyboard
from states import MainFlow
from models import CRITERIA, MIN_RATING, MAX_RATING
from decimal import Decimal

router = Router()


@router.message(MainFlow.searching_studio)
async def handle_search(message: Message, state: FSMContext, **data):
    _ = data["_"]  # функция перевода из middleware

    query = message.text.strip()
    studios = await search_studios(query)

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
            avg=rating['avg_rating'] or 'N/A'
        )
        await message.answer(text)
        await start_rating(message, state, studio['id'])
    else:
        await message.answer(
            _("multiple_studios"),
            reply_markup=get_studios_keyboard(studios)
        )
        await state.set_state(MainFlow.selecting_studio)


@router.callback_query(MainFlow.selecting_studio, lambda c: c.data.startswith("studio:"))
async def select_studio(call: CallbackQuery, state: FSMContext, **data):
    _ = data["_"]
    studio_id = int(call.data.split(":")[1])
    await start_rating(call, state, studio_id)
    await call.answer()


async def start_rating(sender: Message | CallbackQuery, state: FSMContext, studio_id: int):
    # Получаем _ из data (middleware передаёт его в каждый обработчик)
    if isinstance(sender, Message):
        _ = sender.data["_"] if hasattr(sender, "data") else (lambda k, **kw: k)
        user_id = sender.from_user.id
    else:
        _ = sender.message.data["_"] if hasattr(sender.message, "data") else (lambda k, **kw: k)
        user_id = sender.from_user.id

    user = await get_user(user_id)
    if user and user.get('banned', False):
        text = _("banned_message")
        if isinstance(sender, Message):
            await sender.answer(text)
        else:
            await sender.message.answer(text)
        return

    if not await check_rate_limit(user_id):
        text = _("rate_limit")
        if isinstance(sender, Message):
            await sender.answer(text)
        else:
            await sender.message.answer(text)
        return

    if await check_existing_rating(user_id, studio_id):
        text = _("already_rated")
        if isinstance(sender, Message):
            await sender.answer(text)
        else:
            await sender.message.answer(text)
        return

    await state.update_data(
        studio_id=studio_id,
        ratings={},
        skipped=[],
        current_index=0,
        current_rating=0
    )
    await state.set_state(MainFlow.rating_criterion)
    await show_current_criterion(sender, state)


async def show_current_criterion(sender: Message | CallbackQuery, state: FSMContext):
    data_state = await state.get_data()
    idx = data_state.get("current_index", 0)

    # Получаем функцию перевода
    if isinstance(sender, Message):
        _ = sender.data["_"] if hasattr(sender, "data") else (lambda k, **kw: k)
    else:
        _ = sender.message.data["_"] if hasattr(sender.message, "data") else (lambda k, **kw: k)

    if idx >= len(CRITERIA):
        await state.set_state(MainFlow.verification)
        msg = sender if isinstance(sender, Message) else sender.message
        await msg.answer(_("verification_prompt"))
        return

    criterion = CRITERIA[idx]
    current_val = data_state.get("current_rating", 0)

    text = (
        f"{_('rating_instruction')}\n\n"
        f"{_('criterion').format(num=idx + 1, total=len(CRITERIA))}\n"
        f"<b>{criterion.title}</b>\n"
        f"{criterion.description}\n\n"
        f"{_('current_rating').format(val=current_val)}"
    )

    keyboard = get_rating_keyboard(current_val)

    if isinstance(sender, Message):
        await sender.answer(text, reply_markup=keyboard, parse_mode="HTML")
    else:
        await sender.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data.startswith("set:"))
async def set_rating(call: CallbackQuery, state: FSMContext, **data):
    _ = data["_"]
    try:
        value = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        await call.answer(_("error"), show_alert=True)
        return

    await state.update_data(current_rating=value)
    await show_current_criterion(call, state)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "confirm")
async def confirm_rating(call: CallbackQuery, state: FSMContext, **data):
    _ = data["_"]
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
    await show_current_criterion(call, state)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "skip")
async def skip_rating(call: CallbackQuery, state: FSMContext, **data):
    _ = data["_"]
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
    await show_current_criterion(call, state)
    await call.answer()


@router.callback_query(MainFlow.rating_criterion, lambda c: c.data == "cancel")
async def cancel_rating(call: CallbackQuery, state: FSMContext, **data):
    _ = data["_"]
    await state.clear()
    await call.message.edit_text(_("rating_canceled"))
    await call.answer()


@router.message(MainFlow.verification)
async def handle_verification(message: Message, state: FSMContext, **data):
    _ = data["_"]
    verified_prints = message.text.strip()

    if not verified_prints:
        await message.answer(_("verification_prompt"))
        return

    state_data = await state.get_data()
    studio_id = state_data["studio_id"]
    ratings = state_data["ratings"]
    skipped = state_data["skipped"]

    await save_rating(
        message.from_user.id,
        studio_id,
        ratings,
        skipped,
        verified_prints
    )

    await message.answer(_("rating_saved"))
    await state.clear()
