from datetime import date

from utils.database import get_user_info

from .models import ScheduleType

async def get_schedule(schedule_type: ScheduleType, user_id: int, target_date: date):
    match schedule_type:
        case ScheduleType.PERSONAL:
            return await get_personal_schedule(user_id)

async def get_personal_schedule(user_id: int):
    user_info = get_user_info(user_id)
    group, subgroup = user_info["user_group"], user_info["user_subgroup"]

    return f"Расписание для группы {group} подгруппы {subgroup}!"