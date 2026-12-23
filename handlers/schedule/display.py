from services.schedule.models import ScheduleContext
from services.schedule.service import get_schedule


async def display_schedule(
        event: Message | CallbackQuery,
        context: ScheduleContext,
        start_date: date | None = None
) -> None:
    schedule = await get_schedule(context)

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(schedule)
        await event.answer()
    else:
        await event.answer(schedule)