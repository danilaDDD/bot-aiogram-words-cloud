import os

from dotenv import dotenv_values
from pydantic_settings import BaseSettings, SettingsConfigDict

from bot.path import BASE_DIR, get_env_file_path


class Settings(BaseSettings):
    ENV: str
    BOT_TOKEN: str
    DB_NAME: str = ""
    SCHEDULED: str
    DEBUG: bool = False
    GOOGLE_CREDENTIALS_FILE: str = ""
    GOOGLE_SHEET_ID: str = ""

    def get_database_url(self) -> str:
        return f"sqlite+aiosqlite:///{BASE_DIR}/db/{self.DB_NAME if self.DB_NAME else self.ENV}.db"

    def get_env_file_path(self) -> str:
        return self.e

    model_config = SettingsConfigDict(
        env_file_encoding = 'utf-8',
    )

def load_settings() -> Settings:
    env = os.getenv('ENV', 'prod')
    env_path = get_env_file_path(env=env)
    env_vars = dotenv_values(env_path)
    env_vars['ENV'] = env
    return Settings(_env_file=env_path, **env_vars)