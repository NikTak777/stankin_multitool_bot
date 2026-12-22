from aiogram import Router, F
from aiogram.filters import Command, CallbackQuery
from aiogram.types import Message

profile_router = Router()


@profile_router.message(Command("schedule", "sch"))
async def personal_schedule_message(msg: Message):
    pass


@profile_router.callback(F.data == "personal_schedule")
async def personal_schedule_callback(clb: CallbackQuery):
    pass