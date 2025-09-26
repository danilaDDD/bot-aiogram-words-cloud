from aiogram import Router, F

unknown_router = Router()

@unknown_router.message(F.text)
async def unknown_handler(message):
    await message.answer("Извините, я не понимаю эту команду. Пожалуйста, используйте /start для начала.")