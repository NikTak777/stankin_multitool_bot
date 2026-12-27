from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

from .display import display_schedule
from services.schedule.models import ScheduleContext, ScheduleType
from services.schedule.api import get_available_professors
from services.schedule.professor import(
    sanitize_professor_slug,
    is_full_slug,
    get_last_professor,
    save_last_professor
)
from states.schedule import ScheduleState
from keyboards.back_to_menu import get_back_inline_keyboard
from keyboards.schedule.professor import (
    get_select_professor_keyboard,
    get_professor_not_found_keyboard
)
from utils.time import get_now_time


PROFESSOR_PROMPT = (
    "👨‍🏫 Введите <b>фамилию преподавателя</b> "
    "или ФИО полностью "
    "(например <code>Иванов И.И</code>)."
)

SAVED_PROFESSOR_NOT_FOUND = (
    "⚠️ Сохранённый преподаватель не найден "
    "в расписании.\n\n"
    + PROFESSOR_PROMPT
)

professor_router = Router()

MAX_PROFESSORS = 25


@professor_router.message(Command("professor", "prof", "pr"))
@private_only
@ensure_user_in_db
@sync_username
async def professor_schedule_message(msg: Message, state: FSMContext):
    await open_professor_schedule(msg, state)


@professor_router.callback_query(F.data == "professor_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def professor_schedule_callback(clb: CallbackQuery, state: FSMContext):
    await open_professor_schedule(clb, state)


@professor_router.callback_query(F.data == "professor_change")
@private_only
@sync_username
async def change_professor(
        clb: CallbackQuery,
        state: FSMContext
):
    await state.clear()
    await start_professor_selection(clb, state)


@professor_router.message(
    ScheduleState.entering_professor_name,
    F.text
)
@private_only
@sync_username
async def receive_professor_name(
        msg: Message,
        state: FSMContext
):
    raw = msg.text.strip()
    slug = sanitize_professor_slug(raw)

    if len(slug) < 3:
        await msg.answer(
            "Введите минимум три символа.",
            reply_markup=get_professor_not_found_keyboard()
        )
        return

    if is_full_slug(slug):
        await show_professor_schedule(
            event=msg,
            state=state,
            professor=raw
        )
        return

    response = await get_available_professors(slug)

    if response["status"] == 404:
        await msg.answer(
            "❌ Преподаватель не найден. Попробуйте ещё раз.",
            reply_markup=get_professor_not_found_keyboard()
        )
        return

    if response["status"] != 200:
        await msg.answer(
            "❌ Ошибка получения списка преподавателей.",
            reply_markup=get_professor_not_found_keyboard()
        )
        return

    professors = response["data"]

    if not professors:
        await msg.answer(
            text="⚠️ Преподаватель не найден.",
            reply_markup=get_professor_not_found_keyboard()
        )
        return

    text = "👨‍🏫 Выберите преподавателя:"

    total = len(professors)
    show_refine = total > MAX_PROFESSORS

    if show_refine:
        professors = professors[:MAX_PROFESSORS]

        text += (
            f"\n\n⚠️ Найдено совпадений: <b>{total}</b>."
            f"\nПоказаны первые {MAX_PROFESSORS}."
            "\n\nЕсли нужного преподавателя нет в списке, "
            "попробуйте уточнить запрос, например, "
            "добавив инициалы."
        )

    await msg.answer(
        text=text,
        reply_markup=get_select_professor_keyboard(
            professors_list=professors,
            show_refine=show_refine
        ),
        parse_mode="HTML"
    )

    await state.set_state(
        ScheduleState.select_professor_name
    )


@professor_router.callback_query(
    ScheduleState.select_professor_name,
    F.data.startswith("professor_select_")
)
@sync_username
async def select_professor(
        clb: CallbackQuery,
        state: FSMContext
):
    professor = clb.data.removeprefix("professor_select_")

    await show_professor_schedule(
        event=clb,
        state=state,
        professor=professor
    )

async def open_professor_schedule(
        event: Message | CallbackQuery,
        state: FSMContext
):
    await state.clear()

    professor = get_last_professor(event.from_user.id)

    if not professor:
        await start_professor_selection(event, state)
        return

    await show_professor_schedule(
        event=event,
        state=state,
        professor=professor,
        saved=True
    )


async def start_professor_selection(
        event: Message | CallbackQuery,
        state: FSMContext
):
    await state.set_state(ScheduleState.entering_professor_name)

    keyboard = get_back_inline_keyboard("start")

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text=PROFESSOR_PROMPT,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        await event.answer()
    else:
        await event.answer(
            text=PROFESSOR_PROMPT,
            reply_markup=keyboard,
            parse_mode="HTML"
        )


async def show_professor_schedule(
        event: Message | CallbackQuery,
        state: FSMContext,
        professor: str,
        saved: bool = False
):
    user_id = event.from_user.id
    slug = sanitize_professor_slug(professor)

    context = ScheduleContext(
        schedule_type=ScheduleType.PROFESSOR,
        user_id=user_id,
        target_date=get_now_time().date(),
        professor_slug=slug
    )

    error = await display_schedule(
        event=event,
        context=context,
        not_found_text=SAVED_PROFESSOR_NOT_FOUND if saved else None
    )

    if error == "not_found":
        if saved:
            save_last_professor(user_id, None)

        await state.set_state(
            ScheduleState.entering_professor_name
        )
        return

    if error:
        return

    if not saved:
        save_last_professor(user_id, professor)

    await state.clear()