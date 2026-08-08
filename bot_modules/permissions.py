from .config import get_allowed_user_ids


def is_allowed(user_id: int) -> bool:
    return user_id in get_allowed_user_ids()