from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from aiogram.filters.callback_data import CallbackData
from datetime import date, datetime, timedelta
from typing import Literal

from services.schedule.models import ScheduleType, ScheduleContext
from utils.time import get_now_time

DAY_NAMES = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб")


class ScheduleNav(CallbackData, prefix="s"):
    type: ScheduleType
    ref: str | None
    subgroup: Literal["A", "B", "Common"] | None
    start: str
    send: str
    offset: int | Literal["pick"]


def get_schedule_keyboard(
        context: ScheduleContext,
        start_date: date | None = None
) -> InlineKeyboardMarkup:
    """
    Создаёт универсальную клавиатуру расписания.
    Отображает шесть учебных дней.
    """
    builder = InlineKeyboardBuilder()

    today = get_now_time().date()
    start = start_date or today

    ref = {
        ScheduleType.PERSONAL: context.group_name,
        ScheduleType.FRIEND: str(context.friend_id),
        ScheduleType.GROUP: context.group_name,
        ScheduleType.PROFESSOR: context.professor_slug,
    }[context.schedule_type]

    for i in range(7):
        day = start + timedelta(days=i)

        if day.weekday() == 6:
            continue

        selected = day == context.target_date
        text_on_button = f"{DAY_NAMES[day.weekday()]} ({day:%d.%m})"

        clb = ScheduleNav(
            type=context.schedule_type,
            ref=ref,
            subgroup=context.subgroup,
            start=start.strftime("%Y%m%d"),
            send=today.strftime("%Y%m%d"),
            offset=i
        )

        if selected:
            builder.button(text=text_on_button, callback_data=clb, style="success")
        else:
            builder.button(text=text_on_button, callback_data=clb)

    prev_clb = ScheduleNav(
        type=context.schedule_type,
        ref=ref,
        subgroup=context.subgroup,
        start=(start - timedelta(weeks=1)).strftime("%Y%m%d"),
        send=today.strftime("%Y%m%d"),
        offset=0
    )

    next_clb = ScheduleNav(
        type=context.schedule_type,
        ref=ref,
        subgroup=context.subgroup,
        start=(start + timedelta(weeks=1)).strftime("%Y%m%d"),
        send=today.strftime("%Y%m%d"),
        offset=0
    )

    builder.button(text="◀️ Назад", callback_data=prev_clb)
    builder.button(text="▶️ Вперёд", callback_data=next_clb)

    builder.button(text="⬅️ Назад в меню", callback_data="start")

    builder.adjust(3, 3, 2, 1)
    return builder.as_markup()