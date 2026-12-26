# tasks/daily_schedule
import asyncio
import logging
from datetime import datetime, timedelta
import pytz
from datetime import date

from services.schedule.models import ScheduleContext, ScheduleType
from services.schedule.service import get_schedule
from services.schedule.formatter import format_schedule
from services.notifications.daily_schedule import START_HOUR, ALLOWED_HOURS, SEND_TIME_WINDOW
from utils.logger import write_user_log
from utils.database_utils.group_chats import get_registered_groups
from utils.database_utils.task_management import get_task_status

logger = logging.getLogger(__name__)

from bot import bot

tz_moscow = pytz.timezone("Europe/Moscow")

# антидубль только "в этот час" для конкретной даты
# ключ: (group_name, 'YYYY-MM-DD', hour)
_sent_this_hour: set[tuple[str, str, int]] = set()


def _now_msk() -> datetime:
    return datetime.now(tz=tz_moscow)


def _is_within_night_window(hour: int) -> bool:
    return hour in ALLOWED_HOURS

def _compute_target_date(now: datetime) -> date:
    """Вечером отправляет расписание на завтра, утром — на сегодня."""
    if now.hour >= START_HOUR:
        return (now + timedelta(days=1)).date()
    return now.date()


async def send_daily_schedule():
    """
    Проверяем раз в час. Если час совпадает с send_hour группы и сейчас :00 минут —
    отправляем расписание. Антидубль действует только на этот (group, date, hour).
    """
    write_user_log(f"⏳ Планировщик расписаний запущен (окно {SEND_TIME_WINDOW}).")

    while True:
        try:
            # Проверяем, включен ли таск
            if not get_task_status("daily_schedule"):
                await asyncio.sleep(3600)  # Спим час, если таск выключен
                continue
            
            now = _now_msk()

            if not _is_within_night_window(now.hour):
                next_start = now.replace(
                    hour=START_HOUR,
                    minute=0,
                    second=0,
                    microsecond=0
                )

                if now >= next_start:
                    next_start += timedelta(days=1)

                await asyncio.sleep((next_start - now).total_seconds())
                continue

            if now.minute != 0:
                next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
                await asyncio.sleep((next_hour - now).total_seconds())
                continue

            groups = await asyncio.to_thread(
                get_registered_groups,
                send_hour=now.hour
            )

            target_date = _compute_target_date(now)

            for group_name, group_data in groups.items():

                key = (
                    group_name,
                    target_date.isoformat(),
                    now.hour
                )

                if key in _sent_this_hour:
                    continue

                try:
                    sent = await send_schedule_to_group(
                        group_name=group_name,
                        group_data=group_data,
                        target_date=target_date
                    )

                    if sent:
                        _sent_this_hour.add(key)

                        logger.info(
                            "Расписание на %s отправлено в %s",
                            target_date,
                            group_name
                        )

                except Exception:
                    logger.exception(
                        "Ошибка отправки расписания группе %s",
                        group_name
                    )

            # Удаляем записи только за прошедшие даты
            today_iso = _now_msk().date().isoformat()

            expired_keys = {
                key for key in _sent_this_hour
                if key[1] < today_iso
            }

            _sent_this_hour.difference_update(expired_keys)

            # спим ровно до следующего часа
            now2 = _now_msk()
            next_hour = (now2 + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
            await asyncio.sleep((next_hour - now2).total_seconds())

        except Exception as e:
            write_user_log(f"❌ Ошибка планировщика расписаний: {e}")
            await asyncio.sleep(60)


async def send_schedule_to_group(
        group_name: str,
        group_data: dict,
        target_date: date
) -> bool:
    """Отправляет расписание в зарегистрированный чат."""

    context = ScheduleContext(
        schedule_type=ScheduleType.GROUP,
        user_id=group_data["registered_by"],
        target_date=target_date,
        group=group_name,
        subgroup="Common"
    )

    error, lessons = await get_schedule(context)

    if error:
        logger.warning(
            "Не удалось получить расписание группы %s. Ошибка: %s",
            group_name,
            error
        )
        return False

    text = format_schedule(
        context=context,
        error=None,
        lessons=lessons,
        compact=group_data["compact_schedule"]
    )

    await bot.send_message(
        chat_id=group_data["chat_id"],
        text=text,
        parse_mode="HTML"
    )

    return True
