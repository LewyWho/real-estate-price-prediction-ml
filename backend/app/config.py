import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def _parse_cors_origins(raw_value: str | None) -> list[str]:
    if not raw_value:
        return ["http://localhost:5173", "http://127.0.0.1:5173"]

    value = raw_value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]

    origins = [origin.strip().strip('"').strip("'") for origin in value.split(",")]
    return [origin for origin in origins if origin]


@dataclass(frozen=True)
class Settings:
    api_title: str = os.getenv("API_TITLE", "Real Estate Analytics API")
    env: str = os.getenv("ENV", "development")
    cors_origins: tuple[str, ...] = tuple(_parse_cors_origins(os.getenv("CORS_ORIGINS")))


settings = Settings()
