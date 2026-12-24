from aiogram import types
from aiogram.types import ChatMemberAdministrator, ChatMemberOwner
from aiogram.exceptions import TelegramBadRequest

from utils.group_utils import load_groups
from utils.database import get_real_user_name

from bot import bot

from config import ADMIN_ID


async def get_user_name(obj) -> str:
    """Возвращает настоящее имя пользователя, если оно есть в БД, иначе — Telegram full_name."""
    # Определяем, что передано - Message или User
    if hasattr(obj, 'from_user'):
        user = obj.from_user  # Это Message
    else:
        user = obj  # Это User

    user_id = user.id
    user_name = get_real_user_name(user_id)

    # Формируем полное имя из Telegram данных
    full_name = user.full_name or f"{user.first_name or ''} {user.last_name or ''}".strip()
    if not full_name and user.username:
        full_name = f"@{user.username}"

    return user_name if user_name else full_name or "Пользователь"

async def is_admin(chat_id: int, user_id: int) -> bool:
    """Проверяет, является ли пользователь админом или владельцем группы."""
    chat_member = await bot.get_chat_member(chat_id, user_id)
    return isinstance(chat_member, (ChatMemberAdministrator, ChatMemberOwner))


async def is_user_accessible(user_id: int) -> bool:
    """Проверяет, доступен ли пользователь для бота."""
    try:
        await bot.get_chat(user_id)
        return True
    except TelegramBadRequest:
        return False


async def is_user_group_admin(user_id: int) -> str | None:
    """
    Проверяет, является ли пользователь старостой (админом) группы.
    Возвращает название группы, если он админ, иначе None.
    """
    groups = await load_groups()

    user_group = next(
        (group for group, data in groups.items() if data.get("registered_by") == user_id),
        None
    )

    return user_group


def is_user_bot_admin(user: types.User) -> bool:
    if user.id == ADMIN_ID:
        return True
    return False