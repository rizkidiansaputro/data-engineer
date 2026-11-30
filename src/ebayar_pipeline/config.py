import os


class ConfigError(Exception):
    pass


def database_url() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise ConfigError("env DATABASE_URL belum diisi")
    return url
