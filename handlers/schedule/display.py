from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup
from datetime import date

from services.schedule.models import ScheduleContext, ScheduleType
from services.schedule.service import get_schedule
from services.schedule.formatter import format_schedule
from services.schedule.preferences import is_compact_schedule
from keyboards.schedule.navigation import get_schedule_keyboard
from keyboards.back_to_menu import get_back_inline_keyboard
from keyboards.schedule.professor import get_professor_not_found_keyboard
from services.schedule.analytics import track_schedule_view


async def display_schedule(
        event: Message | CallbackQuery,
        context: ScheduleContext,
        start_date: date | None = None,
        *,
        not_found_text: str | None = None
) -> str | None:
    
    error, lessons = await get_schedule(context)

    if error == "not_found" and not_found_text:
        text = not_found_text
    else:
        compact = (
            await is_compact_schedule(context.user_id)
            if not error else False
        )

        text = format_schedule(
            context=context,
            error=error,
            lessons=lessons,
            compact=compact
        )

    keyboard = get_schedule_reply_markup(
        context=context,
        start_date=start_date,
        error=error
    )

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text=text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        await event.answer()
    else:
        await event.answer(
            text=text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    if not error:
        await track_schedule_view(context)

    return error


def get_schedule_reply_markup(
        context: ScheduleContext,
        start_date: date | None,
        error: str | None
) -> InlineKeyboardMarkup:
    """Выбирает клавиатуру в зависимости от результата запроса."""

    if error == "not_found":

        match context.schedule_type:

            case ScheduleType.PROFESSOR:
                return get_professor_not_found_keyboard()

            case ScheduleType.FRIEND:
                return get_back_inline_keyboard("friends_edit_menu")

            case ScheduleType.GROUP:
                return get_back_inline_keyboard("group_schedule")

            case ScheduleType.PERSONAL:
                return get_back_inline_keyboard("start")

    return get_schedule_keyboard(context, start_date)