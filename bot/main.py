import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot.handlers import setup_handlers
from bot.initial import settings
from bot.loggers import *
from bot.middlewares.initial import setup_middlewares

bot = Bot(
    token=settings.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

setup_middlewares(dp)
setup_handlers(dp)

# Запуск бота
async def main():
    scheduler = None
    try:
        if settings.SCHEDULED:
            from bot.jobs.scheduler import JobScheduler
            scheduler = JobScheduler()
            # Запускаем планировщик задач
            await scheduler.start_jobs(bot=bot)

        await dp.start_polling(bot, skip_updates=True)
    except Exception as e:
        error_logger.error(f"Ошибка запуска бота: {e}")

    finally:
        if settings.SCHEDULED == True and scheduler:
            await scheduler.stop_jobs()
        logging.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
