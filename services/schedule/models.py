from enum import StrEnum
from dataclasses import dataclass
from datetime import date
from aiogram.types import Message


class ScheduleType(StrEnum):
    PERSONAL = "personal"
    FRIEND = "friend"
    GROUP = "group"
    PROFESSOR = "professor"


@dataclass(frozen=True)
class ScheduleContext:
    schedule_type: ScheduleType
    user_id: int
    target_date: date

    friend_id: int | None = None
    group_name: str | None = None
    subgroup: str | None = None
    professor_slug: str | None = None