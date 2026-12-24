from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from handlers.group.selection import start_group_selection
from services.schedule.models import ScheduleContext, ScheduleType
from services.group.models import GroupSelectionPurpose
from utils.time import get_now_time

group_router = Router()


@group_router.callback_query(F.data == "group_schedule")
async def group_schedule_callback(clb: CallbackQuery, state: FSMContext):
    await start_group_selection(
        event=clb,
        state=state,
        purpose=GroupSelectionPurpose.GROUP_SCHEDULE
    )