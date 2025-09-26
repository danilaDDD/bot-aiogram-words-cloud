import os

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine

from bot.settings import Settings, load_settings


@pytest.fixture(scope="session", autouse=True)
def setup():
    os.environ["ENV"] = "test"

@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()

