from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from datetime import date, timedelta

from keyboards.schedule.navigation import ScheduleNav
from utils.logger import write_user_log
from utils.time import get_now_time

from .display import display_schedule
from .context import get_context_from_callback


navigation_router = Router()


@navigation_router.callback_query(ScheduleNav.filter(F.offset != "pick"))
async def navigation_schedule_callback(
        clb: CallbackQuery,
        callback_data: ScheduleNav
):
    write_user_log(callback_data)

    today = get_now_time().date()

    if callback_data.send != today.strftime("%Y%m%d"):
        start_date = today
        target_date = today
    else:
        start_date = date.fromisoformat(callback_data.start)
        target_date = start_date + timedelta(days=callback_data.offset)

    if target_date.weekday() == 6:
        target_date += timedelta(days=1)

    context = get_context_from_callback(
        data=callback_data,
        user_id=clb.from_user.id,
        target_date=target_date
    )

    try:
        await display_schedule(
            event=clb,
            context=context,
            start_date=start_date
        )

    except TelegramBadRequest as e:
        if "message is not modified" not in e.message:
            raise

        await clb.answer()
