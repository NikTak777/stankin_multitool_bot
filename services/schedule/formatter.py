import re
from html import escape
from typing import Any, List, Dict
from datetime import datetime

from .models import ScheduleContext, ScheduleType


SUBJECT_TYPES = {
    "Lecture": "Лекция",
    "Seminar": "Семинар",
    "Laboratory": "Лабораторная"
}

SUBGROUPS = {
    "A": "А",
    "B": "Б"
}

ERROR_MESSAGES = {
    "http_error": "⚠️ Ошибка сервера расписания.",
    "bad_json": "⚠️ Некорректный ответ сервера.",
    "connection": "⚠️ Не удалось подключиться к серверу.",
    "timeout": "⚠️ Сервер не ответил вовремя.",
    "invalid_params": "⚠️ Некорректные параметры запроса."
}


def format_schedule(
        context: ScheduleContext,
        error: str | None,
        lessons: list[dict],
        *,
        compact: bool = True
) -> str:
    """Формирует расписание с учётом пользовательских настроек."""

    if error:
        return format_schedule_error(context, error)

    if context.schedule_type == ScheduleType.PROFESSOR:
        return format_professor_schedule(context, lessons, compact=compact)

    return format_group_schedule(context, lessons, compact=compact)


def format_group_schedule(
        context: ScheduleContext,
        lessons: list[dict],
        *,
        compact: bool = True
) -> str:
    """Формирует расписание учебной группы."""

    group = escape(context.group or "—")
    subgroup = format_subgroup(context.subgroup)
    target_date = context.target_date.strftime("%d.%m")

    if not lessons:
        if subgroup:
            return (
                f"📅 На {target_date} у {group} "
                f"подгруппы {subgroup} занятий нет."
            )

        return (
            f"📅 На {target_date} у группы "
            f"{group} занятий нет."
        )

    if compact:
        if subgroup:
            header = (
                f"📅 Расписание {group} подгруппы "
                f"{subgroup} на {target_date}:"
            )
        else:
            header = (
                f"📅 Расписание группы {group} "
                f"на {target_date}:"
            )

    else:
        header = f"📅 Расписание группы <b>{group}</b>"

        if subgroup:
            header += f" подгруппы <b>{subgroup}</b>"

        header += f" на <b>{target_date}</b>"

    formatted_lessons = [
        format_lesson(lesson, compact=compact)
        for lesson in lessons
    ]

    return header + "\n\n" + "\n\n".join(formatted_lessons)


def format_professor_schedule(
        context: ScheduleContext,
        lessons: list[dict],
        *,
        compact: bool = True
) -> str:
    """Формирует расписание преподавателя."""

    professor = format_professor_name(context.professor_slug)
    target_date = context.target_date.strftime("%d.%m")

    if not lessons:
        return (
            f"📅 На <b>{target_date}</b> у преподавателя "
            f"<b>{professor}</b> занятий нет."
        )

    if compact:
        header = (
            f"📅 Расписание преподавателя "
            f"<b>{professor}</b> на <b>{target_date}</b>:"
        )

    else:
        header = (
            f"👨‍🏫 Расписание преподавателя <b>{professor}</b>\n"
            f"📅 На <b>{target_date}</b>"
        )

    lessons = merge_parallel_lessons(lessons)

    formatted_lessons = [
        format_lesson(
            lesson,
            is_professor=True,
            compact=compact
        )
        for lesson in lessons
    ]

    return header + "\n\n" + "\n\n".join(formatted_lessons)


def format_lesson(
        lesson: dict,
        is_professor: bool = False,
        *,
        compact: bool = True
) -> str:
    """Формирует текст одного занятия."""

    title = escape(lesson.get("title") or "—")
    lesson_type = format_lesson_type(lesson.get("type") or "—")
    classroom = escape(lesson.get("classroom") or "Не указана")

    time_start = escape(lesson["time"]["start"])
    time_end = escape(lesson["time"]["end"])

    subgroup = format_subgroup(lesson.get("subgroup"))

    time = f"⏰ <b>{time_start} — {time_end}</b>"

    if is_professor:
        group = escape(lesson.get("group") or "—")

        group_label = "группы" if "," in group else "группа"

        if compact:
            info = f"{group_label} <b>{group}</b>"
        else:
            info = f"👥 {group_label.capitalize()}: {group}"

    else:
        lecturer = escape(lesson.get("lecturer") or "Не указан")

        if compact:
            info = lecturer
        else:
            info = f"👨‍🏫 Преподаватель: {lecturer}"

    if compact:
        subgroup_info = f", подгруппа {subgroup}" if subgroup else ""

        if is_professor:
            time = f"⏰ <b>{time_start} — {time_end}, ауд. {classroom}</b>"
        else:
            info += f", ауд. {classroom}"

        return (
            f"{time}{subgroup_info}\n"
            f" {title} ({lesson_type})\n"
            f" {info}"
        )

    subgroup_info = f" • Подгруппа {subgroup}" if subgroup else ""

    return (
        f"{time}{subgroup_info}\n"
        f"📚 {title} ({lesson_type})\n"
        f"{info}\n"
        f"📍 Аудитория: {classroom}"
    )


def format_lesson_type(lesson_type: str) -> str:
    return escape(SUBJECT_TYPES.get(lesson_type, lesson_type))


def format_subgroup(subgroup: str | None) -> str:
    return SUBGROUPS.get(subgroup, "")


def merge_parallel_lessons(
    lessons: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Одно занятие на несколько групп (общая лекция и т.п.) — один блок,
    список групп через запятую. Ключ совпадения: время, название, тип,
    подгруппа, аудитория.
    """
    merged_order: List[tuple] = []
    template: Dict[tuple, Dict[str, Any]] = {}
    groups_by_key: Dict[tuple, List[str]] = {}

    for subj in lessons:
        sg = subj.get("subgroup", "Common")
        room = str(subj.get("classroom") or "").strip()
        key = (
            subj["time"]["start"],
            subj["time"]["end"],
            str(subj.get("title") or "").strip(),
            str(subj.get("type") or "").strip(),
            sg,
            room,
        )
        if key not in template:
            template[key] = dict(subj)
            groups_by_key[key] = []
            merged_order.append(key)
        g = subj.get("group")
        if g and g not in groups_by_key[key]:
            groups_by_key[key].append(g)

    out: List[Dict[str, Any]] = []
    for key in merged_order:
        row = dict(template[key])
        groups = groups_by_key[key]
        if groups:
            row["group"] = ", ".join(sorted(groups))
        out.append(row)

    out.sort(key=lambda x: datetime.strptime(x["time"]["start"], "%H:%M"))
    return out


def format_schedule_error(context: ScheduleContext, error: str) -> str:
    """Формирует сообщение об ошибке получения расписания."""

    if error == "not_found":
        group = escape(context.group or "—")

        match context.schedule_type:

            case ScheduleType.PERSONAL:
                return (
                    "⚠️ Расписание вашей группы "
                    "пока недоступно."
                )

            case ScheduleType.FRIEND:
                return (
                    f"⚠️ Расписание группы вашего друга "
                    f"<b>{group}</b> пока недоступно."
                )

            case ScheduleType.GROUP:
                return (
                    f"⚠️ Расписание группы "
                    f"<b>{group}</b> не найдено."
                )

            case ScheduleType.PROFESSOR:
                return (
                    "❌ Преподаватель не найден.\n\n"
                    "Попробуйте ввести ФИО ещё раз."
                )

    return ERROR_MESSAGES.get(
        error,
        "⚠️ Не удалось получить расписание."
    )


def format_professor_name(professor: str | None) -> str:
    """Форматирует ФИО преподавателя для отображения."""

    if not professor:
        return "—"

    name = professor.strip()
    name = re.sub(r"_\d+$", "", name)
    name = name.replace("_", " ")

    if re.search(r"\s[А-ЯЁA-Z]\.\s*[А-ЯЁA-Z]$", name, re.I):
        name += "."

    return escape(name)