from typing import Callable, Any, Dict, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from bot.loggers import error_logger


class LoggingMiddleware(BaseMiddleware):
    def __init__(self, ):
        super().__init__()

    async def __call__(self, handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]], event: TelegramObject,
                       data: Dict[str, Any]) -> Any:
        try:
            return await handler(event, data)
        except Exception as e:
            error_logger.error(f"Error in command event {handler}: {e}")
            raise e