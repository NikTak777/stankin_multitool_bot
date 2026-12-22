from aiogram import Router, F
from aiogram.filters import Command, CallbackQuery
from aiogram.types import Message

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db

profile_router = Router()


@profile_router.message(Command("schedule", "sch"))
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_message(msg: Message):
    pass


@profile_router.callback(F.data == "personal_schedule")
@private_only
@ensure_user_in_db
@sync_username
async def personal_schedule_callback(clb: CallbackQuery):
    pass