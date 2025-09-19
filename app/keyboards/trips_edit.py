from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton
)
import aiosqlite
from aiogram.utils.keyboard import ReplyKeyboardBuilder


edit_trip = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='📝 Название'),
         KeyboardButton(text='📊 Описание')],
        [KeyboardButton(text="⏰ Дата начала"),
         KeyboardButton(text="⌛️ Дата окончания")],
        [KeyboardButton(text='⏪ Назад')]
    ],
    input_field_placeholder='Выбери что хочешь поменять',
    resize_keyboard=True
)


locations_edit = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text='Имя локации'),
            KeyboardButton(text='Дату'),
        ], [KeyboardButton(text="⏪ Назад")]
    ],
    input_field_placeholder="Выбери что ты хочешь поменять"
)

