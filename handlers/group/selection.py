from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from handlers.schedule.display import display_schedule
from services.group.models import GroupSelectionPurpose
from services.schedule.models import ScheduleContext, ScheduleType
from keyboards.group import (
    get_enter_code_group_keyboard,
    get_select_year_group_keyboard,
    get_select_name_group_keyboard,
    get_select_subgroup_keyboard
)
from states.group_state import GroupSelectState
from utils.time import get_now_time

async def start_group_selection(
        event: Message | CallbackQuery,
        state: FSMContext,
        purpose: GroupSelectionPurpose
) -> None:

    await state.set_state(GroupSelectState.choosing_code)
    await state.update_data(purpose=purpose)

    text = (
        "Выберите код вашей группы\n"
        "или\n"
        "Введите номер вашей группы (например, ИДБ-23-10):"
    )

    callback_target = {
        GroupSelectionPurpose.PROFILE: "info",
        GroupSelectionPurpose.PERSONAL_SCHEDULE: "start",
        GroupSelectionPurpose.GROUP_SCHEDULE: "personal_schedule"
    }[purpose]

    keyboard = await get_enter_code_group_keyboard(
        callback_target=callback_target
    )

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text=text,
            reply_markup=keyboard
        )
        await event.answer()
    else:
        await event.answer(
            text=text,
            reply_markup=keyboard
        )


async def process_selected_group(
        event: Message | CallbackQuery,
        state: FSMContext,
        group: str
):
    data = await state.get_data()
    purpose = GroupSelectionPurpose(data["purpose"])

    if purpose == GroupSelectionPurpose.GROUP_SCHEDULE:
        await state.clear()

        await display_schedule(
            event=event,
            context=ScheduleContext(
                schedule_type=ScheduleType.GROUP,
                user_id=event.from_user.id,
                target_date=get_now_time().date(),
                group=group,
                subgroup="Common"
            )
        )
        return

    await state.update_data(group_name=group)
    await state.set_state(GroupSelectState.choosing_subgroup)

    text = "Выберите вашу подгруппу:"
    keyboard = await get_select_subgroup_keyboard()

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(text, reply_markup=keyboard)
        await event.answer()
    else:
        await event.answer(text, reply_markup=keyboard)