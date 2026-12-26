import asyncio
import json
import aiohttp
import logging
from datetime import date
from aiohttp import ClientTimeout
from urllib.parse import quote

from config import SCHEDULE_API_BASE_URL


logger = logging.getLogger(__name__)


async def fetch_group_schedule(
        group: str,
        subgroup: str,
        target_date: date
) -> tuple[str | None, list[dict]]:

    group_slug = quote(group, safe="")
    url = f"{SCHEDULE_API_BASE_URL}/schedule/{group_slug}"

    params = {
        "subgroup": subgroup,
        "day": target_date.day,
        "month": target_date.month
    }

    return await _fetch_schedule(url, params)


async def fetch_professor_schedule(
        professor: str,
        target_date: date
) -> tuple[str | None, list[dict]]:

    professor_slug = quote(professor, safe="")
    url = f"{SCHEDULE_API_BASE_URL}/schedule/professor/{professor_slug}"

    params = {
        "day": target_date.day,
        "month": target_date.month
    }

    return await _fetch_schedule(url, params)


async def fetch_classroom_schedule(
        classroom: str,
        target_date: date
) -> tuple[str | None, list[dict]]:

    classroom_slug = quote(classroom, safe="")
    url = f"{SCHEDULE_API_BASE_URL}/schedule/classroom/{classroom_slug}"

    params = {
        "day": target_date.day,
        "month": target_date.month
    }

    return await _fetch_schedule(url, params)


async def _fetch_schedule(
        url: str,
        params: dict
) -> tuple[str | None, list[dict]]:

    timeout = ClientTimeout(total=20)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=params) as resp:

                if resp.status == 404:
                    return "not_found", []

                if resp.status == 422:
                    logger.warning(
                        "Некорректные параметры запроса расписания. "
                        "URL=%s, params=%s",
                        url, params
                    )
                    return "invalid_params", []

                if resp.status != 200:
                    logger.error(
                        "Ошибка API расписания. HTTP=%s, URL=%s",
                        resp.status, url
                    )
                    return "http_error", []

                try:
                    data = await resp.json()
                except (json.JSONDecodeError, aiohttp.ContentTypeError):
                    logger.error(
                        "API расписания вернул некорректный JSON. URL=%s",
                        url
                    )
                    return "bad_json", []

                if not isinstance(data, dict):
                    logger.error(
                        "Некорректная структура ответа API. URL=%s",
                        url
                    )
                    return "bad_json", []

                lessons = data.get("lessons")

                if not isinstance(lessons, list):
                    logger.error(
                        "Отсутствует или некорректно поле lessons. URL=%s",
                        url
                    )
                    return "bad_json", []

                return None, lessons

    except asyncio.TimeoutError:
        logger.warning(
            "Превышено время ожидания API расписания. URL=%s",
            url
        )
        return "timeout", []

    except aiohttp.ClientError as e:
        logger.error(
            "Ошибка подключения к API расписания. URL=%s, error=%s",
            url, e
        )
        return "connection", []


async def get_available_professors(last_name: str):
    url = f"{SCHEDULE_API_BASE_URL}/professor"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                params={"last_name": last_name}
            ) as resp:
                if resp.status == 404:
                    return {"status": 404, "data": []}

                if resp.status != 200:
                    logger.error(
                        "Ошибка получения списка преподавателей. HTTP=%s",
                        resp.status
                    )
                    return {"status": resp.status, "data": []}

                return await resp.json()

    except asyncio.TimeoutError:
        logger.warning(
            "Превышено время ожидания списка преподавателей"
        )
        return {"status": 408, "data": []}

    except (json.JSONDecodeError, aiohttp.ContentTypeError):
        logger.error(
            "Некорректный JSON при получении списка преподавателей"
        )
        return {"status": 502, "data": []}

    except aiohttp.ClientError as e:
        logger.error(
            "Ошибка получения списка преподавателей. error=%s",
            e
        )
        return {"status": 500, "data": []}