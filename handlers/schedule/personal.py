from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from handlers.group.selection import start_group_selection
from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

from .display import display_schedule
from services.schedule.models import ScheduleContext, ScheduleType
from services.group.service import get_user_group
from services.group.models import GroupSelectionPurpose
from utils.time import get_now_time


personal_router = Router()


@personal_router.message(Command("schedule", "sch"))
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_message(msg: Message, state: FSMContext):
    await open_personal_schedule(msg, state)


@personal_router.callback_query(F.data == "personal_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_callback(clb: CallbackQuery, state: FSMContext):
    await open_personal_schedule(clb, state)


async def open_personal_schedule(
        event: Message | CallbackQuery,
        state: FSMContext
) -> None:

    user_id = event.from_user.id
    group, subgroup = get_user_group(user_id)

    if not group or not subgroup:
        await start_group_selection(
            event=event,
            state=state,
            purpose=GroupSelectionPurpose.PERSONAL_SCHEDULE
        )
        return

    await display_schedule(
        event=event,
        context=ScheduleContext(
            schedule_type=ScheduleType.PERSONAL,
            user_id=user_id,
            target_date=get_now_time().date(),
            group=group,
            subgroup=subgroup
        ),
        start_date=get_now_time().date()
    )