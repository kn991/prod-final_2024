from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton
)


fields = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Возраст"),
            KeyboardButton(text="Город"),
            KeyboardButton(text='О себе')
        ]
    ],
    resize_keyboard=True,
    input_field_placeholder="Выберите что ты хочешь поменять"
)
