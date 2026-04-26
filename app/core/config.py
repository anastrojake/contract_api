import os
import logging
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger("contract_api")


def get_env_file() -> str:
    env = os.getenv("ENV", "dev")

    if env == "test":
        logger.info("Using TEST environment (.env.test)")
        return ".env.test"

    logger.info("Using DEV environment (.env)")
    return ".env"


class Settings(BaseSettings):
    DATABASE_URL: str = ""
    REDIS_URL: str = ""

    model_config = SettingsConfigDict(
        env_file=get_env_file(),
        extra="ignore",
    )


settings = Settings()