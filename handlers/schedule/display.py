from dataclasses import dataclass
from aiogram.types import Message

@dataclass
class ScheduleUserInfo:
    message: Message
    is_callback: bool

async def display_schedule(sui: ScheduleUserInfo):
    if sui.is_callback:
        await sui.message.edit_text("Аллилуйя! Сообщение отредактировано")
    else:
        await sui.message.answer("Аллилуйя! Сообщение отправлено")