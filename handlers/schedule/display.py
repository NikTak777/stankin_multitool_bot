from aiogram.types import Message, CallbackQuery
from datetime import date

from services.schedule.models import ScheduleContext
from services.schedule.service import get_schedule

from keyboards.schedule.navigation import get_schedule_keyboard


async def display_schedule(
        event: Message | CallbackQuery,
        context: ScheduleContext,
        start_date: date | None = None
) -> None:
    schedule = await get_schedule(context)

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text=schedule,
            reply_markup=get_schedule_keyboard(context, start_date)
        )
        await event.answer()
    else:
        await event.answer(
            text=schedule,
            reply_markup=get_schedule_keyboard(context, start_date)
        )