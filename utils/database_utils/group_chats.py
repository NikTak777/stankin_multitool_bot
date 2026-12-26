from utils.db_connection import get_db_connection


def register_group_chat(
        chat_id: int,
        group_name: str,
        registered_by: int
) -> bool:
    """Регистрирует групповой чат."""

    with get_db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            INSERT INTO group_chats (
                chat_id,
                group_name,
                registered_by
            )
            VALUES (%s, %s, %s)
            ON CONFLICT DO NOTHING
            RETURNING chat_id
        """, (chat_id, group_name, registered_by))

        return cur.fetchone() is not None


def get_group_chat(chat_id: int) -> dict | None:
    """Получает информацию о зарегистрированном чате."""

    with get_db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            SELECT chat_id, group_name, registered_by,
                   send_hour, compact_schedule
            FROM group_chats
            WHERE chat_id = %s
        """, (chat_id,))

        result = cur.fetchone()

        if not result:
            return None

        return {
            "chat_id": result[0],
            "group_name": result[1],
            "registered_by": result[2],
            "send_hour": result[3],
            "compact_schedule": result[4]
        }


def get_group_by_admin(user_id: int) -> dict | None:
    """Получает группу, зарегистрированную пользователем."""

    with get_db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            SELECT chat_id, group_name, registered_by,
                   send_hour, compact_schedule
            FROM group_chats
            WHERE registered_by = %s
            ORDER BY created_at, chat_id
            LIMIT 1
        """, (user_id,))

        result = cur.fetchone()

        if not result:
            return None

        return {
            "chat_id": result[0],
            "group_name": result[1],
            "registered_by": result[2],
            "send_hour": result[3],
            "compact_schedule": result[4]
        }


def get_registered_groups(
        send_hour: int | None = None
) -> dict:
    """Получает зарегистрированные группы."""

    with get_db_connection() as con:
        cur = con.cursor()

        query = """
            SELECT group_name, chat_id, registered_by,
                   send_hour, compact_schedule
            FROM group_chats
        """

        params = ()

        if send_hour is not None:
            query += " WHERE send_hour = %s"
            params = (send_hour,)

        cur.execute(query, params)

        return {
            row[0]: {
                "chat_id": row[1],
                "registered_by": row[2],
                "send_hour": row[3],
                "compact_schedule": row[4]
            }
            for row in cur.fetchall()
        }


def update_group_send_hour(
        group_name: str,
        user_id: int,
        send_hour: int
) -> bool:
    """Изменяет время отправки расписания."""

    with get_db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            UPDATE group_chats
            SET send_hour = %s
            WHERE group_name = %s
              AND registered_by = %s
        """, (send_hour, group_name, user_id))

        return cur.rowcount > 0


def delete_group_chat(
        group_name: str,
        user_id: int
) -> bool:
    """Удаляет регистрацию группового чата."""

    with get_db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            DELETE FROM group_chats
            WHERE group_name = %s
              AND registered_by = %s
        """, (group_name, user_id))

        return cur.rowcount > 0