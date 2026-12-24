import re

from utils.database import get_user_info, update_last_professor_fio

def sanitize_professor_slug(name: str) -> str:
    """Так же, как sanitize_professor_filename в multitool_api (имя файла без .json)."""
    s = name.strip()
    for c in '<>:"/\\|?*':
        s = s.replace(c, "_")
    s = re.sub(r"\s+", " ", s).strip().rstrip('.')
    return s


def is_full_slug(name: str) -> bool:
    """Проверяет, пришло ли полное ФИО или же просто фамилия"""
    return " " in name and "." in name


def get_last_professor(user_id: int) -> str | None:
    user_info = get_user_info(user_id)

    if not user_info:
        return None

    return user_info.get("last_professor_fio")


def save_last_professor(
        user_id: int,
        professor: str | None
) -> None:
    update_last_professor_fio(user_id, professor)


