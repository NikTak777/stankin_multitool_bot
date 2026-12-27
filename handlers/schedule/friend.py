from aiogram import Router, F
from aiogram.types import CallbackQuery

from .display import display_schedule
from services.schedule.models import ScheduleContext, ScheduleType
from services.group.service import get_user_group
from utils.database_utils.friends import check_existing_friend
from utils.time import get_now_time

friend_router = Router()


@friend_router.callback_query(F.data.regexp(r"^friend_schedule_[0-9]+$"))
async def friend_schedule_callback(clb: CallbackQuery):
    user_id = clb.from_user.id
    friend_id = int(clb.data.split("_")[-1])

    if not check_existing_friend(user_id, friend_id):
        await clb.answer(
            "Этот пользователь больше не является вашим другом.",
            show_alert=True
        )
        return

    group, subgroup = get_user_group(friend_id)

    if not group or not subgroup:
        await clb.answer(
            "Друг ещё не указал группу или подгруппу.",
            show_alert=True
        )
        return

    today = get_now_time().date()

    await display_schedule(
        event=clb,
        context=ScheduleContext(
            schedule_type=ScheduleType.FRIEND,
            user_id=user_id,
            target_date=today,
            group=group,
            subgroup=subgroup
        ),
        start_date=today
    )