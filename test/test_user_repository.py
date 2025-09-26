import pytest

from bot.database.connection import session_factory
from bot.database.models import User
from bot.database.repositories.user_repository import UserRepository
from test.utils import clean, get_all

@pytest.mark.asyncio
async def test_add_user():
    async with session_factory() as session:
        await clean(User, session, commit=True)

    async with UserRepository() as repository:
        user = User(telegram_id=17817871778172781, username="@DanilaNikitin",
                    phone="+79113874810", first_name="John", last_name="Smith")
        repository.add(user)
        await repository.commit()

    async with session_factory() as session:
        users = await get_all(User, session)
        assert len(users) == 1