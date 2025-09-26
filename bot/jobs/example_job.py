from aiogram import Bot

from bot.loggers import error_logger, info_logger


class ExampleJob:
    @classmethod
    async def start(cls, bot: Bot):
        pass