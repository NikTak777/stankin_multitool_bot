from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_select_professor_keyboard(
        professors_list: list[str],
        show_refine: bool = False
) -> InlineKeyboardMarkup:

    builder = InlineKeyboardBuilder()

    for professor in professors_list:
        builder.button(
            text=professor,
            callback_data=f"professor_select_{professor}"
        )

    builder.adjust(1)

    if show_refine:
        builder.row(
            InlineKeyboardButton(
                text="🔍 Уточнить запрос",
                callback_data="professor_change"
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data="start"
        )
    )

    return builder.as_markup()


def get_professor_not_found_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Назад в меню",
                    callback_data="start"
                ),
                InlineKeyboardButton(
                    text="🔄 Заново",
                    callback_data="professor_change"
                )
            ]
        ]
    )
