from services.schedule.models import ScheduleUserInfo
from services.schedule.service import get_schedule


async def display_schedule(sui: ScheduleUserInfo) -> None:
    schedule = await get_schedule(
        schedule_type=sui.schedule_type,
        user_id=sui.user_id,
        target_date=sui.target_date
    )

    if sui.is_callback:
        await sui.message.edit_text(schedule)
    else:
        await sui.message.answer(schedule)