from aiogram.types import Message, CallbackQuery
from datetime import date

from services.schedule.models import ScheduleContext
from services.schedule.service import get_schedule
from services.schedule.formatter import format_schedule
from keyboards.schedule.navigation import get_schedule_keyboard
from services.schedule.analytics import track_schedule_view


async def display_schedule(
        event: Message | CallbackQuery,
        context: ScheduleContext,
        start_date: date | None = None
) -> str | None:
    error, lessons = await get_schedule(context)

    text = format_schedule(
        context=context,
        error=error,
        lessons=lessons
    )

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text=text,
            reply_markup=get_schedule_keyboard(context, start_date),
            parse_mode = "HTML"
        )
        await event.answer()
    else:
        await event.answer(
            text=text,
            reply_markup=get_schedule_keyboard(context, start_date),
            parse_mode="HTML"
        )

    if not error:
        await track_schedule_view(context)

    return error