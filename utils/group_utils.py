import re
from aiogram.types import ChatMemberAdministrator, ChatMemberOwner

from bot import bot
from utils.logger import write_user_log


def is_valid_group_name(name: str) -> bool:
    """
    Проверяет имя группы:
    - Формат: XXX-00-00
    - или:   XXX-00-00(...)
    """
    pattern = r"^[А-ЯЁ]{2,}-\d{2}-\d{2}(\(.*\))?$"
    return bool(re.match(pattern, name))


async def is_bot_admin(chat_id: int) -> bool:
    """Проверяет, является ли сам бот админом группы."""
    try:
        bot_member = await bot.get_chat_member(chat_id, bot.id)
        return isinstance(bot_member, (ChatMemberAdministrator, ChatMemberOwner))
    except Exception as e:
        print(f"⚠️ Ошибка при проверке прав бота в группе {chat_id}: {e}")
        return False


SUBGROUPS_MAPPING: dict[str, str] = {
        "A": "А",
        "B": "Б"
    }

def format_subgroup(user_subgroup: str) -> str:
    """Переводит обозначения подгруппы с английского на русский"""
    clean_subgroup: str = user_subgroup.strip().upper()
    return SUBGROUPS_MAPPING.get(
        clean_subgroup, # key
        clean_subgroup  # default
    )
