from aiogram import Router, F
from aiogram.types import CallbackQuery

from .display import display_schedule
from services.schedule.models import ScheduleUserInfo, ScheduleType
from utils.time import get_now_time

friend_router = Router()


@friend_router.callback_query(F.data == "friend_schedule")
async def friend_schedule_callback(clb: CallbackQuery):
    await display_schedule(
        event=clb,
        context=ScheduleContext(
            schedule_type=ScheduleType.FRIEND,
            user_id=clb.from_user.id,
            target_date=get_now_time().date(),
            friend_id=12345
        ),
        start_date=get_now_time().date()
    )