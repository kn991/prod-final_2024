from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram import Router, F
import aiosqlite
from geopy.geocoders import Nominatim
from app.keyboards.menu import start_menu


router_for_registration = Router()


class Reg(StatesGroup):
    age = State()
    city = State()
    bio = State()


@router_for_registration.message(F.text == "⏪ Назад")
@router_for_registration.message(Command("start"))
async def hello(message: Message, state: FSMContext):
    await state.clear()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        async with db.execute('SELECT id FROM users WHERE user_id = ?', (message.from_user.id,)) as cursor:
            exists = await cursor.fetchone()

    if not exists:
        await state.set_state(Reg.age)
        await message.answer(
            'Давай знакомится! Введи свой возраст:', reply_markup=ReplyKeyboardRemove()
        )
    else:
        await message.answer('Привет! Ты уже зарегистрирован)\nОтправь мне /edit_my_profile чтобы изменить профиль',
                             reply_markup=start_menu)


@router_for_registration.message(Reg.age)
async def set_age(message: Message, state: FSMContext):
    if message.text.isdigit():
        await state.update_data(name=message.from_user.username)
        await state.update_data(age=message.text)
        await state.set_state(Reg.city)
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='📍 Поделиться местоположением', request_location=True)]],
            resize_keyboard=True
        )
        await message.answer('📍 Поделись геопозицией', reply_markup=keyboard)
    else:
        await message.answer('Не понял, введи свой возраст')


@router_for_registration.message(Reg.bio)
async def set_bio(message: Message, state: FSMContext):
    if len(message.text) < 10:
        await message.answer("Слишком короткое")
    elif len(message.text) > 100:
        await message.answer('Это слишком много')
    else:
        await state.update_data(bio=message.text)
        data = await state.get_data()
        await state.clear()
        if message.from_user.username is None:
            name = message.from_user.first_name
            if message.from_user.last_name:
                name += message.from_user.last_name
        else:
            name = message.from_user.username
        async with aiosqlite.connect('app/instance/travels.db') as db:
            await db.execute('''
                INSERT INTO users (name, user_id, age, city, bio) VALUES (?, ?, ?, ?, ?)''',
                            (name,
                             message.from_user.id, data.get('age'), data.get('city'), data.get('bio')))
            await db.commit()

        await message.answer(
            f"👽Имя: {data.get('name')}\n🗓Возраст: {data.get('age')}\r\n📍 Город: {data.get('city')}\r\n✍️ О себе: {data.get('bio')}",
            reply_markup=start_menu
        )


@router_for_registration.message(F.text, Reg.city)
async def get_loc(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    await state.set_state(Reg.bio)
    await message.answer('✍️ Теперь введи что-нибудь о себе', reply_markup=ReplyKeyboardRemove())


@router_for_registration.message(F.location, Reg.city)
async def handle_location(message: Message, state: FSMContext):
    geolocator = Nominatim(user_agent="my_geocoder")
    lat, lon = message.location.latitude, message.location.longitude

    # Получаем обратную геокодированную информацию по координатам
    location = geolocator.reverse((lat, lon))

    # Извлекаем город и страну из информации о местоположении
    address = location.raw['address']
    city = address.get('city', '')
    country = address.get('country', '')
    res = f"{city}, {country}"
    # Отправляем сообщение с полученными данными
    await message.answer(f"Город: {city}\nСтрана: {country}")
    await message.answer('Теперь расскажите о себе, например как в Telegram', reply_markup=ReplyKeyboardRemove())
    await state.update_data(city=res)
    await state.set_state(Reg.bio)
