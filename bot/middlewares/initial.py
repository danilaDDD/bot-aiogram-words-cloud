from aiogram import Dispatcher

from bot.middlewares.logging_middleware import LoggingMiddleware


def setup_middlewares(dp: Dispatcher):
    dp.update.middleware(LoggingMiddleware())