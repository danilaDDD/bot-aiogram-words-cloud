from aiogram import Dispatcher

from bot.handlers.start_handler import start_router
from bot.handlers.unknown_handler import unknown_router


def setup_handlers(dp: Dispatcher):
    dp.include_router(start_router)
    dp.include_router(unknown_router)