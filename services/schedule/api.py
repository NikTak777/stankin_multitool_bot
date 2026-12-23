import asyncio
import json
import aiohttp

from datetime import date
from aiohttp import ClientTimeout
from urllib.parse import quote

from config import SCHEDULE_API_BASE_URL


async def fetch_group_schedule(
        group: str,
        subgroup: str,
        target_date: date
) -> tuple[str | None, list[dict]]:
    """
    GET /schedule/{group}?subgroup=&day=&month=
    Возвращает (сообщение_об_ошибке_или_None, список_занятий).
    При успехе ошибка None; список может быть пустым.
    """
    group_slug = quote(group, safe="")
    url = f"{SCHEDULE_API_BASE_URL}/schedule/{group_slug}"

    timeout = ClientTimeout(total=20)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                url,
                params={
                    "subgroup": subgroup,
                    "day": target_date.day,
                    "month": target_date.month
                },
            ) as resp:
                text_body = await resp.text()
                if resp.status == 404:
                    return "not_found", []
                if resp.status != 200:
                    return "http_error", []
                try:
                    data = json.loads(text_body)
                except json.JSONDecodeError:
                    return "bad_json", []
                lessons = data.get("lessons")
                if not isinstance(lessons, list):
                    return "bad_json", []
                return None, lessons
    except aiohttp.ClientError:
        return "connection", []
    except asyncio.TimeoutError:
        return "timeout", []