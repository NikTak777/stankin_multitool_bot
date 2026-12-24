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
    def add_button(text: str, offset: int | Literal["pick"],
                   start: date, selected: bool = None):
        builder.button(
            text=text,
            callback_data=ScheduleNav(
                type=context.schedule_type,
                ref=ref,
                subgroup=context.subgroup,
                start=start,
                send=today.strftime("%Y%m%d"),
                offset=offset
            ),
            style="success" if selected else None
        )

    builder = InlineKeyboardBuilder()

    today = get_now_time().date()
    start = start_date or today

    ref = {
        ScheduleType.PERSONAL: context.group,
        ScheduleType.FRIEND: context.group,
        ScheduleType.GROUP: context.group,
        ScheduleType.PROFESSOR: context.professor_slug,
    }[context.schedule_type]

    for i in range(7):
        day = start + timedelta(days=i)

        if day.weekday() == 6:
            continue

        selected = day == context.target_date
        text_on_button = f"{DAY_NAMES[day.weekday()]} ({day:%d.%m})"

        add_button(
            text=text_on_button,
            start=start.strftime("%Y%m%d"),
            offset=i,
            selected=selected
        )

    selected_offset = (context.target_date - start).days

    add_button(
        text="◀️ Назад",
        start=(start - timedelta(weeks=1)).strftime("%Y%m%d"),
        offset=selected_offset,
        selected=False
    )

    add_button(
        text="▶️ Вперёд",
        start=(start + timedelta(weeks=1)).strftime("%Y%m%d"),
        offset=selected_offset,
        selected=False
    )

    add_button(
        text="🔀 Другой день",
        start=start.strftime("%Y%m%d"),
        offset="pick"
    )

    if context.schedule_type == ScheduleType.PROFESSOR:
        builder.button(
            text="👨‍🏫 Другой преподаватель",
            callback_data="professor_change"
        )
    else:
        builder.button(
            text="👥 Чужая группа",
            callback_data="group_schedule"
        )

    if context.schedule_type == ScheduleType.FRIEND:
        builder.button(
            text="⬅️ К списку друзей",
            callback_data="friends_edit_menu"
        )
    else:
        builder.button(
            text="⬅️ Назад в меню",
            callback_data="start"
        )

    builder.adjust(3, 3, 2, 2, 1)
    return builder.as_markup()