import os

from dotenv import load_dotenv

load_dotenv()


def get_token() -> str:
    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError("DISCORD_TOKEN is missing from .env")

    return token


def get_allowed_user_ids() -> set[int]:
    raw = os.getenv("ALLOWED_USER_IDS", "")

    user_ids = set()

    for value in raw.split(","):
        value = value.strip()

        if value:
            try:
                user_ids.add(int(value))
            except ValueError:
                raise RuntimeError(
                    f"Invalid Discord user ID in ALLOWED_USER_IDS: {value}"
                )

    return user_ids


def get_max_file_size() -> int:
    return int(os.getenv("MAX_FILE_SIZE_MB", "10")) * 1024 * 1024


def get_timeout() -> int:
    return int(os.getenv("DEOBF_TIMEOUT_SECONDS", "120"))