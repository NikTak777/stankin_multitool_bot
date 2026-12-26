from utils.database import get_user_info

def get_user_group(user_id: int) -> tuple[str | None, str | None]:
    user_info = get_user_info(user_id)

    if not user_info:
        return None, None

    return user_info["user_group"], user_info["user_subgroup"]