from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder


CANCEL = "❌ Отмена"


def get_numbers_keyboard(
        count: int,
        width: int
) -> ReplyKeyboardMarkup:
    """Создаёт числовую клавиатуру с кнопкой отмены."""

    builder = ReplyKeyboardBuilder()

    for number in range(1, count + 1):
        builder.button(text=str(number))

    builder.adjust(width)

    builder.row(
        KeyboardButton(text=CANCEL)
    )

    return builder.as_markup(resize_keyboard=True)