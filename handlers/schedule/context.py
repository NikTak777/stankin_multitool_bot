from datetime import date

from keyboards.schedule.navigation import ScheduleNav
from services.schedule.models import ScheduleContext, ScheduleType


def get_context_from_callback(
        data: ScheduleNav,
        user_id: int,
        target_date: date
) -> ScheduleContext:
    """Восстанавливает контекст расписания из callback."""

    if not data.ref:
        raise ValueError("Отсутствует идентификатор расписания")

    context = ScheduleContext(
        schedule_type=data.type,
        user_id=user_id,
        target_date=target_date
    )

    match data.type:

        case ScheduleType.PERSONAL | ScheduleType.GROUP:
            context.group = data.ref
            context.subgroup = data.subgroup

        case ScheduleType.PROFESSOR:
            context.professor_slug = data.ref

        case ScheduleType.FRIEND:
            context.friend_id = int(data.ref)

    return context