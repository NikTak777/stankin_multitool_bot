from datetime import date

from utils.database import get_user_info

from .models import ScheduleType

async def get_schedule(schedule_type: ScheduleType, user_id: int, target_date: date, friend_id: int):
    match schedule_type:

        case ScheduleType.PERSONAL:
            return await get_personal_schedule(user_id, target_date)

        case ScheduleType.FRIEND:
            return await get_friend_schedule(user_id, target_date, friend_id)

        case ScheduleType.GROUP:
            return await get_group_schedule()

        case ScheduleType.PROFESSOR:
            return await get_professor_schedule()

async def get_personal_schedule(user_id: int, target_date: date):
    user_info = get_user_info(user_id)
    group, subgroup = user_info["user_group"], user_info["user_subgroup"]

    return f"Твоё расписание для группы {group} подгруппы {subgroup} на дату {target_date}!"


async def get_friend_schedule(user_id: int, target_date: date, friend_id: int):
    user_info = get_user_info(friend_id)
    group, subgroup = user_info["user_group"], user_info["user_subgroup"]

    return f"Расписание друга для группы {group} подгруппы {subgroup} на дату {target_date}!"


async def get_group_schedule():
    pass


async def get_professor_schedule():
    pass