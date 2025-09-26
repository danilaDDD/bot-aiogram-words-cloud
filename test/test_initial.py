import pytest

from bot.settings import Settings


@pytest.mark.asyncio
async def test_initial(settings: Settings):
    assert settings is not None
    assert settings.ENV == "test"