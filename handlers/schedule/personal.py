from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

from .display import display_schedule
from services.schedule.models import ScheduleUserInfo, ScheduleType

from utils.time import get_now_time

profile_router = Router()


@profile_router.message(Command("schedule", "sch"))
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_message(msg: Message):
    await display_schedule(
        ScheduleUserInfo(
            message=msg,
            user_id=msg.from_user.id,
            is_callback=False,
            schedule_type=ScheduleType.PERSONAL,
            target_date=get_now_time().date()
        )
    )


@profile_router.callback_query(F.data == "personal_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_callback(clb: CallbackQuery):
    await display_schedule(
        ScheduleUserInfo(
            message=clb.message,
            user_id=clb.from_user.id,
            is_callback=True,
            schedule_type=ScheduleType.PERSONAL,
            target_date=get_now_time().date()
        )
    )