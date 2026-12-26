from enum import StrEnum
from dataclasses import dataclass
from datetime import date


class ScheduleType(StrEnum):
    PERSONAL = "p"
    FRIEND = "f"
    GROUP = "g"
    PROFESSOR = "t"


@dataclass()
class ScheduleContext:
    schedule_type: ScheduleType
    user_id: int
    target_date: date

    group: str | None = None
    subgroup: str | None = None
    professor_slug: str | None = None