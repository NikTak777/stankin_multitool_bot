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
                    return "invalid_params", []

                if resp.status != 200:
                    return "http_error", []

                try:
                    data = await resp.json()
                except (json.JSONDecodeError, aiohttp.ContentTypeError):
                    return "bad_json", []

                if not isinstance(data, dict):
                    return "bad_json", []

                lessons = data.get("lessons")

                if not isinstance(lessons, list):
                    return "bad_json", []

                return None, lessons

    except asyncio.TimeoutError:
        return "timeout", []

    except aiohttp.ClientError:
        return "connection", []


async def get_available_professors(last_name: str):
    url = f"{SCHEDULE_API_BASE_URL}/professor"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                params={"last_name": last_name}
            ) as resp:
                response = await resp.json()
                if resp.status != 200:
                    return {
                        "status": resp.status,
                        "data": []
                    }
                return response
    except aiohttp.ClientError:
        return {
            "status": 500,
            "data": []
        }
    except asyncio.TimeoutError:
        return {
            "status": 408,
            "data": []
        }