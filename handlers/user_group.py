from aiogram import types, Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove

from utils.logger import write_user_log
from utils.group_utils import is_valid_group_name, format_subgroup
from utils.database import set_user_group_subgroup
from states.group_state import GroupSelectState

from keyboards.back_to_menu import get_back_inline_keyboard
from keyboards.cancel_keyboard import get_cancel_inline_keyboard
from keyboards.group import (
    get_enter_code_group_keyboard,
    get_select_year_group_keyboard,
    get_select_name_group_keyboard,
    get_select_subgroup_keyboard
)

from services.group.api import check_group_schedule
from services.group.models import GroupSelectionPurpose

from decorators.private_only import private_only
from decorators.sync_username import sync_username
from decorators.ensure_user_in_db import ensure_user_in_db


router = Router()


# Обработчик команды /group
@router.message(Command("group"))
@private_only
@ensure_user_in_db
@sync_username
async def cmd_user_group(msg: Message, state: FSMContext):
    write_user_log(f"Пользователь {msg.from_user.full_name} ({msg.from_user.id}) вызвал /group")
    await start_group_selection(
        event=msg,
        state=state,
        purpose=GroupSelectionPurpose.PROFILE
    )


# Выбор кода группы ХХХ через inline-клавиатуру
@router.callback_query(F.data == "group")
@sync_username
async def user_code_group_input(clb: CallbackQuery, state: FSMContext):
    write_user_log(f"Пользователь {clb.from_user.full_name} ({clb.from_user.id}) нажал кнопку ввода группы")
    await clb.answer()
    await start_group_selection(
        event=clb,
        state=state,
        purpose=GroupSelectionPurpose.PROFILE
    )


# Выбор года группы 00 через inline-клавиатуру
@router.callback_query(StateFilter(GroupSelectState.choosing_code), F.data.startswith("group_code_"))
async def user_year_group_input(callback: CallbackQuery, state: FSMContext):
    selected_code = callback.data.split("_")[2]
    await state.update_data(group_code=selected_code)

    await callback.message.edit_text(
        text="Выберите год поступления вашей группы",
        reply_markup = await get_select_year_group_keyboard(selected_code, callback_target="info")
    )
    await state.set_state(GroupSelectState.choosing_year)


# Выбор названия группы XXX-00-00(prefix) через inline-клавиатуру
@router.callback_query(StateFilter(GroupSelectState.choosing_year), F.data.startswith("group_year_"))
async def user_name_group_input(callback: CallbackQuery, state: FSMContext):
    selected_year = callback.data.split("_")[2]
    await state.update_data(group_year=selected_year)
    selected_code = (await state.get_data())["group_code"]

    await callback.message.edit_text(
        text="Выберите вашу группу:",
        reply_markup = await get_select_name_group_keyboard(selected_code, selected_year, callback_target="info")
    )
    await state.set_state(GroupSelectState.choosing_group)


# Выбор подгруппы А или Б через inline-клавиатуру
@router.callback_query(StateFilter(GroupSelectState.choosing_group), F.data.startswith("group_name_"))
async def user_name_subgroup_input(callback: CallbackQuery, state: FSMContext):
    selected_group = callback.data.split("_")[2]

    await process_selected_group(
        event=callback,
        state=state,
        group=selected_group
    )


# Сохранение данных о группе и подгруппе
@router.callback_query(StateFilter(GroupSelectState.choosing_subgroup), F.data.startswith("subgroup_"))
async def process_subgroup_input(callback: CallbackQuery, state: FSMContext):
    selected_subgroup = callback.data.split("_")[1].upper()
    user_data = await state.get_data()
    user_group = user_data.get("group_name")
    purpose = user_data.get("purpose")
    back_to = {
        GroupSelectionPurpose.PROFILE: "info",
        GroupSelectionPurpose.PERSONAL_SCHEDULE: "personal_schedule",
        GroupSelectionPurpose.GROUP_SCHEDULE: "group_schedule"
    }[purpose]

    set_user_group_subgroup(callback.from_user.id, user_group, selected_subgroup)

    msg = f"Пользователь {callback.from_user.full_name} ({callback.from_user.id}) указал группу: {user_group}, подгруппа: {selected_subgroup}"
    write_user_log(msg)

    msg_to_user = f"✅ Данные сохранены: Группа {user_group}, Подгруппа {format_subgroup(selected_subgroup)}."

    available = await check_group_schedule(user_group)

    if available is False:
        msg_to_user += (
            "\n\n⚠️ Расписание вашей группы "
            "пока не появилось в системе."
        )

        back_to = {
            GroupSelectionPurpose.PROFILE: "info",
            GroupSelectionPurpose.PERSONAL_SCHEDULE: "start",
            GroupSelectionPurpose.GROUP_SCHEDULE: "personal_schedule"
        }[purpose]

    elif available is None:
        msg_to_user += (
            "\n\n⚠️ Не удалось проверить доступность расписания."
        )

    await callback.message.edit_text(
        text=msg_to_user,
        reply_markup=get_back_inline_keyboard(back_to)
    )
    await state.clear()


# Ввод номера группы вручную
@router.message(StateFilter(GroupSelectState.choosing_code))
async def user_full_group_input(message: Message, state: FSMContext):
    selected_group = message.text.strip()

    if not is_valid_group_name(selected_group):
        await message.answer(
            text=(
                "⚠️ Номер группы некорректный!\n\n"
                "Выберете код вашей группы\n"
                "   или\n"
                "Введите в формате XXX-00-00 (например, ИДБ-23-10):"
            ),
            reply_markup = await get_enter_code_group_keyboard()
        )
        return

    await process_selected_group(
        event=message,
        state=state,
        group=selected_group
    )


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