from aiogram import Router, F
from aiogram.types import CallbackQuery
from datetime import date, timedelta

from keyboards.schedule.navigation import ScheduleNav
from utils.logger import write_user_log
from utils.time import get_now_time
from services.schedule.models import ScheduleContext

from .display import display_schedule

navigation_router = Router()


@navigation_router.callback_query(ScheduleNav.filter(F.offset != "pick"))
async def navigation_schedule_callback(
    clb: CallbackQuery,
    callback_data: ScheduleNav
):
    write_user_log(callback_data)

    context = ScheduleContext(
        schedule_type=callback_data.type,
        user_id=clb.from_user.id,
        target_date=date.fromisoformat(callback_data.start) + timedelta(days=callback_data.offset),
        group_name=callback_data.ref
    )

    await display_schedule(
        event=clb,
        context=context,
        start_date=date.fromisoformat(callback_data.start)
    )
