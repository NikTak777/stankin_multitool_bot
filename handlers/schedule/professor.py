from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

from .display import display_schedule
from services.schedule.models import ScheduleContext, ScheduleType
from utils.time import get_now_time

professor_router = Router()


@professor_router.message(Command("professor", "prof", "pr"))
@private_only
@ensure_user_in_db
@sync_username
async def professor_schedule_message(msg: Message):
    await display_schedule(
        event=msg,
        context=ScheduleContext(
            schedule_type=ScheduleType.PROFESSOR,
            user_id=msg.from_user.id,
            target_date=get_now_time().date()
        ),
        start_date=get_now_time().date()
    )


@professor_router.callback_query(F.data == "professor_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def professor_schedule_callback(clb: CallbackQuery):
    await display_schedule(
        event=clb,
        context=ScheduleContext(
            schedule_type=ScheduleType.PROFESSOR,
            user_id=clb.from_user.id,
            target_date=get_now_time().date()
        ),
        start_date=get_now_time().date()
    )