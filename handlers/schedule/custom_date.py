from contextlib import suppress
from datetime import date, timedelta

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboards.schedule.custom_date import CANCEL, get_numbers_keyboard
from keyboards.schedule.navigation import ScheduleNav
from states.schedule import ScheduleState
from utils.time import get_now_time

from .context import get_context_from_callback
from .display import display_schedule


custom_date_router = Router()


@custom_date_router.callback_query(
    ScheduleNav.filter(F.offset == "pick")
)
async def choose_custom_day(
        clb: CallbackQuery,
        callback_data: ScheduleNav,
        state: FSMContext
):
    """Начинает выбор произвольной даты."""

    await clb.answer()

    await state.set_data({
        "nav": callback_data.pack()
    })

    await state.set_state(ScheduleState.choosing_day)

    await clb.message.answer(
        text="Выберите день:",
        reply_markup=get_numbers_keyboard(31, 7)
    )


@custom_date_router.message(
    StateFilter(
        ScheduleState.choosing_day,
        ScheduleState.choosing_month
    ),
    F.text == CANCEL
)
async def cancel_custom_date(
        msg: Message,
        state: FSMContext
):
    """Отменяет выбор произвольной даты."""

    await state.clear()

    await msg.answer(
        text="Выбор даты отменён.",
        reply_markup=ReplyKeyboardRemove()
    )


@custom_date_router.message(
    ScheduleState.choosing_day,
    F.text
)
async def choose_custom_month(
        msg: Message,
        state: FSMContext
):
    """Проверяет выбранный день и запрашивает месяц."""

    text = msg.text.strip()

    if not (
        text.isdecimal()
        and len(text) <= 2
        and 1 <= int(text) <= 31
    ):
        await msg.answer("Введите день от 1 до 31.")
        return

    await state.update_data(day=int(text))

    await state.set_state(ScheduleState.choosing_month)

    await msg.answer(
        text="Выберите месяц:",
        reply_markup=get_numbers_keyboard(12, 4)
    )


@custom_date_router.message(
    ScheduleState.choosing_month,
    F.text
)
async def show_custom_schedule(
        msg: Message,
        state: FSMContext
):
    """Формирует выбранную дату и отображает расписание."""

    text = msg.text.strip()

    if not (
        text.isdecimal()
        and len(text) <= 2
        and 1 <= int(text) <= 12
    ):
        await msg.answer("Введите месяц от 1 до 12.")
        return

    data = await state.get_data()

    today = get_now_time().date()

    try:
        target_date = date(
            today.year,
            int(text),
            data["day"]
        )

    except ValueError:
        await state.set_state(ScheduleState.choosing_day)

        await msg.answer(
            text="Такой даты не существует. Выберите день заново.",
            reply_markup=get_numbers_keyboard(31, 7)
        )
        return

    nav = ScheduleNav.unpack(data["nav"])

    context = get_context_from_callback(
        data=nav,
        user_id=msg.from_user.id,
        target_date=target_date
    )

    shift = (target_date.weekday() - today.weekday()) % 7
    start_date = target_date - timedelta(days=shift)

    await state.clear()

    date_message = await msg.answer(
        text=f"📅 {target_date:%d.%m.%Y}",
        reply_markup=ReplyKeyboardRemove(),
        disable_notification=True
    )
    with suppress(TelegramAPIError):
        await date_message.delete()

    await display_schedule(
        event=msg,
        context=context,
        start_date=start_date
    )


