from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from utils.database import get_user_info

def get_edit_profile_inline_keyboard(user_id: int):
    """Создает клавиатуру редактирования профиля."""
    user_info = get_user_info(user_id) or {}
    notification_status = "✅" if user_info.get("schedule_notifications") else "❌"
    schedule_format = "Компактный" if user_info.get("compact_schedule", True) else "Подробный"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Номер группы", callback_data="group")],
        [InlineKeyboardButton(text="🎂 День рождения", callback_data="start_birthdate_input")],
        [InlineKeyboardButton(text="👤 Никнейм", callback_data="nickname")],
        [InlineKeyboardButton(text="🎁 Вишлист", callback_data="my_wishlist")],
        [InlineKeyboardButton(text=f"📅 Вид расписания: {schedule_format}", callback_data="toggle_schedule_format")],
        [InlineKeyboardButton(text=f"{notification_status} Рассылка расписания", callback_data="toggle_schedule_notifications")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="info")]
    ])
    return keyboard