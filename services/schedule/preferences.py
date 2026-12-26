import asyncio

from utils.database import get_user_info, toggle_compact_schedule


_schedule_format_cache: dict[int, bool] = {}


async def is_compact_schedule(user_id: int) -> bool:
    """Возвращает пользовательский формат расписания."""

    if user_id in _schedule_format_cache:
        return _schedule_format_cache[user_id]

    user_info = await asyncio.to_thread(
        get_user_info,
        user_id
    )

    if not user_info:
        return True

    compact = user_info["compact_schedule"]

    return _schedule_format_cache.setdefault(user_id, compact)


async def switch_schedule_format(user_id: int) -> bool:
    """Переключает формат расписания и обновляет кеш."""

    compact = await asyncio.to_thread(
        toggle_compact_schedule,
        user_id
    )

    _schedule_format_cache[user_id] = compact

    return compact