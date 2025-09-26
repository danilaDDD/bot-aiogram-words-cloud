from aiogram import Router, types, F
from aiogram.filters import CommandStart

from bot.database.repositories.user_repository import UserRepository
from bot.utils.keyboards import Keyboards
from bot.utils.messages import Messages

start_router = Router()

@start_router.message(CommandStart())
async def start_handler(message: types.Message):
    async with UserRepository() as user_repo:
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if user is None:
            await message.answer(text="Зарегистрироваться",
                       reply_markup=Keyboards.get_registry_keyboard())
        else:
            await message.answer(text=Messages.YOUR_ALREADY_REGISTERED)


@start_router.message(F.contact)
async def contact_handler(message: types.Message):
    if message.contact is None or message.contact.user_id != message.from_user.id:
        await message.answer(text="Пожалуйста, отправьте свой контакт, используя кнопку.")
        return

    async with UserRepository() as user_repo:
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if user is not None:
            await message.answer(text=Messages.YOUR_ALREADY_REGISTERED)
            return
        contact = message.contact
        if contact:
            await user_repo.create({
                "telegram_id": contact.user_id,
                "phone": contact.phone_number,
                "username": message.from_user.username,
                "first_name": contact.first_name,
                "last_name": contact.last_name,
            }, commit=True)

            await message.answer(text="Спасибо за регистрацию!", reply_markup=types.ReplyKeyboardRemove())

