from sqlalchemy import Column, String, BigInteger
from bot.database.base import AbsId, AbsCreated


class User(AbsId, AbsCreated):
    __tablename__ = 'users'

    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)

    @property
    def fio(self):
        if self.first_name or self.last_name:
            return f"{self.first_name or ''} {self.last_name or ''}".strip()
        else:
            return self.username or "Unknown User"

    def __repr__(self):
        return f"<User(telegram_id={self.telegram_id})>"








