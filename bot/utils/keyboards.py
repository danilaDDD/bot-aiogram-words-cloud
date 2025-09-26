from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


class Keyboards:
    @classmethod
    def get_registry_keyboard(cls):
        return cls.build_reply_kb_row([KeyboardButton(text="Зарегистрироваться", request_contact=True)])

    @classmethod
    def build_reply_kb_row(cls, buttons: list[str | KeyboardButton]):
        buttons_list = [b if isinstance(b, KeyboardButton) else KeyboardButton(text=b)
                        for b in buttons]
        return ReplyKeyboardMarkup(keyboard=[buttons_list], resize_keyboard=True)