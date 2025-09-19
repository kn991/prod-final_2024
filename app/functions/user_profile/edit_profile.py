from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
import aiosqlite
from geopy.geocoders import Nominatim
from app.keyboards import menu, for_editing

router_for_editing_profile = Router()


class Edit(StatesGroup):
    among = State()
    change_age = State()
    change_city = State()
    change_bio = State()


@router_for_editing_profile.message(F.text == "📊 Изменить профиль")
@router_for_editing_profile.message(Command("edit_my_profile", "edit", "edit_profile"))
async def choose_what_to_change(message: Message, state: FSMContext):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        async with db.execute('SELECT id FROM users WHERE user_id = ?', (message.from_user.id,)) as cursor:
            exists = await cursor.fetchone()

    if not exists:
        await message.answer("🥺 Вы еще не зарегистрированы. Отправьте мне /start")
    else:
        await state.set_state(Edit.among)
        await message.answer("Что хочешь поменять?", reply_markup=for_editing.fields)


@router_for_editing_profile.message(Edit.among, F.text.lower() == "возраст")
async def change_age_among(message: Message, state: FSMContext):
    await state.update_data(nothing=message.text)
    await state.set_state(Edit.change_age)
    await message.answer('Напиши свой возраст числом: ', reply_markup=ReplyKeyboardRemove())


@router_for_editing_profile.message(Edit.among, F.text.lower() == "город")
async def change_city_among(message: Message, state: FSMContext):
    await state.update_data(nothing=message.text)
    await state.set_state(Edit.among)
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='📍 Поделиться местоположением', request_location=True)]],
        resize_keyboard=True
    )
    await message.answer('📍 Поделись геопозицией, чтобы я мог помочь тебе:', reply_markup=keyboard)


@router_for_editing_profile.message(Edit.among, F.text.lower() == "О себе")
async def change_bio_among(message: Message, state: FSMContext):
    await state.update_data(nothing=message.text)
    await state.set_state(Edit.change_bio)
    await message.answer("✍️ Кратко расскажите о себе", reply_markup=ReplyKeyboardRemove())


@router_for_editing_profile.message(Edit.change_age)
async def change_age(message: Message, state: FSMContext):
    if message.text.isdigit():
        async with aiosqlite.connect('app/instance/travels.db') as db:
            cursor = await db.execute('SELECT age FROM users WHERE user_id = ?', (message.from_user.id,))
            old_age = await cursor.fetchone()
        if int(message.text) == old_age:
            await message('Введенный тобой возраст совпадает с указанным ранее', reply_markup=menu.start_menu)
        else:
            async with aiosqlite.connect('app/instance/travels.db') as db:
                await db.execute('UPDATE users SET age = ? WHERE user_id = ?', (message.text, message.from_user.id))
                await db.commit()
            await state.clear()
            await message.answer("✅ Возраст успешно изменен, чтобы увидеть свой профиль отправь мне /me",
                                reply_markup=menu.start_menu)
    else:
        await message.answer("Не понял, напиши свой возраст числом: ")


@router_for_editing_profile.message(Edit.change_bio)
async def change_bio(message: Message, state: FSMContext):
    if len(message.text) > 10:
        async with aiosqlite.connect('app/instance/travels.db') as db:
            await db.execute('UPDATE users SET bio = ? WHERE user_id = ?', (message.text, message.from_user.id))
            await db.commit()
        await state.clear()
        await message.answer("✅ О себе успешно изменено, чтобы увидеть свой профиль ты можешь отправить мне /me",
                             reply_markup=menu.start_menu)
    else:
        await message.answer("Слишком короткое")


@router_for_editing_profile.message(F.location, Edit.among)
async def handle_location(message: Message, state: FSMContext):
    geolocator = Nominatim(user_agent="my_geocoder")
    lat, lon = message.location.latitude, message.location.longitude

    # Получаем обратную геокодированную информацию по координатам
    location = await geolocator.reverse((lat, lon))

    # Извлекаем город и страну из информации о местоположении
    address = location.raw['address']
    city = address.get('city', '')
    country = address.get('country', '')
    res = f"{city}, {country}"

    # Отправляем сообщение с полученными данными
    await message.answer(f"Город: {city}\nСтрана: {country}", reply_markup=ReplyKeyboardRemove())

    # Обновляем город пользователя в базе данных
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('UPDATE users SET city = ? WHERE user_id = ?', (res, message.from_user.id))
        await db.commit()

    await message.answer("✅ Город успешно изменен, чтобы увидеть свой профиль отправь мне /me",
                         reply_markup=menu.start_menu)
