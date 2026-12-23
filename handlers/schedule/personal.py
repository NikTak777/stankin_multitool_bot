from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

from .display import display_schedule
from services.schedule.models import ScheduleContext, ScheduleType
from utils.time import get_now_time

personal_router = Router()


@personal_router.message(Command("schedule", "sch"))
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_message(msg: Message):
    await display_schedule(
        event=msg,
        context=ScheduleContext(
            schedule_type=ScheduleType.PERSONAL,
            user_id=msg.from_user.id,
            target_date=get_now_time().date()
        ),
        start_date=get_now_time().date()
    )


@personal_router.callback_query(F.data == "personal_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_callback(clb: CallbackQuery):
    await display_schedule(
        event=clb,
        context=ScheduleContext(
            schedule_type=ScheduleType.PERSONAL,
            user_id=clb.from_user.id,
            target_date=get_now_time().date()
        ),
        start_date=get_now_time().date()
    )