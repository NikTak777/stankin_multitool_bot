import json
from pathlib import Path

from utils.db_connection import get_db_connection
from utils.database_utils.init_database import init_database


def migrate_group_chats():
    init_database()

    groups = json.loads(
        Path("groups.json").read_text(encoding="utf-8")
    )

    with get_db_connection() as con:
        cur = con.cursor()

        for group_name, data in groups.items():
            cur.execute("""
                INSERT INTO group_chats (
                    group_name,
                    chat_id,
                    registered_by,
                    send_hour
                )
                VALUES (%s, %s, %s, %s)
            """, (
                group_name,
                data["chat_id"],
                data["registered_by"],
                data.get("send_hour", 20)
            ))

    print(f"Перенесено групп: {len(groups)}")


if __name__ == "__main__":
    migrate_group_chats()