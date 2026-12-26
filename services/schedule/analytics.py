import asyncio
import psycopg2

from .models import ScheduleContext
from utils.database_utils.database_statistic import log_user_activity


async def track_schedule_view(context: ScheduleContext) -> None:
    """Регистрирует успешный просмотр расписания."""
    metadata = {
        "type": context.schedule_type.name.lower(),
        "date": context.target_date.isoformat(),
        "group": context.group,
        "subgroup": context.subgroup,
        "professor": context.professor_slug
    }

    metadata = {
        key: value
        for key, value in metadata.items()
        if value is not None
    }

    try:
        await asyncio.to_thread(
            log_user_activity,
            context.user_id,
            "schedule",
            metadata
        )
    except psycopg2.Error:
        return
