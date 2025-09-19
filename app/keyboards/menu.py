from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton
)

start_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👽 Я"),
         KeyboardButton(text="🧳 Путешествия")],
        [KeyboardButton(text="📝 Заметки"),
         KeyboardButton(text="🚙 Маршрут")],
        [KeyboardButton(text="📍 Локации")]
    ], resize_keyboard=True
)

profile_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📊 Изменить профиль")
        ], [KeyboardButton(text="⏪ Назад")]
    ],
    resize_keyboard=True
)

travels_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💡 Создать"),
         KeyboardButton(text="✍️ Изменить")],
        [KeyboardButton(text="💌 Пригласить"),
         KeyboardButton(text="❌ Удалить пользователя"),
         KeyboardButton(text="👓 Интересные места")],
        [KeyboardButton(text="☕️ Кафе и рестораны"),
         KeyboardButton(text="🧩 Найти друга")],
        [KeyboardButton(text="⏪ Назад")]
    ],
    resize_keyboard=True
)

notes_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="💡 Создать заметку"),
            KeyboardButton(text="✍️ Мои заметки")
        ],
        [KeyboardButton(text="⏪ Назад")]
    ],
    resize_keyboard=True
)

location_control = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📍 Добавить локацию"),
            KeyboardButton(text="❌ Удалить локацию"),
        ],
        [KeyboardButton(text="☁️ Погода")],
        [KeyboardButton(text='⏪ Назад')]
    ],
    resize_keyboard=True
)
