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
class ScheduleUserInfo:
    message: Message
    user_id: int
    is_callback: bool
    schedule_type: ScheduleType
    target_date: date