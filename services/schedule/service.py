from datetime import date

from utils.database import get_user_info

from .models import ScheduleType, ScheduleContext
from .api import fetch_group_schedule

async def get_schedule(context: ScheduleContext):
    match context.schedule_type:

        case ScheduleType.PERSONAL:
            return await get_personal_schedule(context)

        case ScheduleType.FRIEND:
            return await get_friend_schedule(context.user_id, context.target_date, context.friend_id)

        case ScheduleType.GROUP:
            return await get_group_schedule(context.group, context.target_date)

        case ScheduleType.PROFESSOR:
            return await get_professor_schedule()

async def get_personal_schedule(context: ScheduleContext):
    if not (context.group_name and context.subgroup):
        user_info = get_user_info(context.user_id)
        context.group_name, context.subgroup = user_info["user_group"], user_info["user_subgroup"]

    return f"Твоё расписание для группы {context.group_name} подгруппы {context.subgroup} на дату {context.target_date}!"


async def get_friend_schedule(user_id: int, target_date: date, friend_id: int):
    user_info = get_user_info(friend_id)
    group, subgroup = user_info["user_group"], user_info["user_subgroup"]

    return f"Расписание друга для группы {group} подгруппы {subgroup} на дату {target_date}!"


async def get_group_schedule(group: str, target_date: date):
    return await fetch_group_schedule(
        group=group,
        subgroup="common",
        target_date=target_date
    )


async def get_professor_schedule():
    pass