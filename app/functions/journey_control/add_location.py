import aiosqlite
from aiogram import Router, F
from aiogram.enums import ParseMode
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from .database_control import travel
from .database_control.travel_locations import get_travel_locations
from app.keyboards.menu import start_menu, location_control
from .database_control.travel import get_travel_details
from .database_control.travel_locations import add_location
import datetime
import aiosqlite

from .weather import get_weather

router_for_add_locations = Router()


class Location(StatesGroup):
    add_location_to_travel = State()
    add_location_name = State()
    add_location_date = State()
    show_locations_id = State()
    delete_location_travel_id = State()
    delete_location_location_name = State()
    location_name_weather = State()
    location_none = State()


@router_for_add_locations.message(Command("add_location"))
async def add_location_to_travel(message: Message, state: FSMContext):
    await state.set_state(Location.add_location_to_travel)


@router_for_add_locations.message(F.text == "📍 Добавить локацию")
@router_for_add_locations.message(Location.add_location_to_travel)
async def add_location_travel_id_received(message: Message, state: FSMContext):
    data = await state.get_data()
    travel_id = data.get('travel_id')
    await state.update_data(travel_id=travel_id)
    await message.answer(
        "✅ Введи название города (локации) без смайлов и спецаильных символов: ",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Location.add_location_name)


@router_for_add_locations.message(Location.add_location_name)
async def add_location_name_received(message: Message, state: FSMContext):
    location_name = message.text
    await message.answer(
        "✅ Супер! Введи дату посещения локации в формате DD-MM-YYYY:"
    )
    await state.update_data(location_name=location_name)
    await state.set_state(Location.add_location_date)


@router_for_add_locations.message(Location.add_location_date)
async def add_location_date_received(message: Message, state: FSMContext):
    try:
        start_date_str = message.text
        start_date = datetime.datetime.strptime(start_date_str, "%d-%m-%Y").date()
        data = await state.get_data()

        if start_date < datetime.datetime.now().date():
            await message.answer(
                "❌ Дата начала посещения локации не может быть в прошлом.\n"
                "Пожалуйста, введите корректную дату начала локации."
            )
            return

        await state.update_data(location_date=start_date)
        await add_location(data.get("travel_id"), data.get("location_name"), start_date)
        await message.answer(
            f"✅ Местоположение \"{data.get('location_name')}\" успешно добавлено в путешествие с *ID* {data.get('travel_id')}",
            ParseMode.MARKDOWN_V2, reply_markup=start_menu
        )
        await state.clear()
    except ValueError:
        await message.answer("❌ Некорректный формат даты. Пожалуйста, введите дату в формате DD-MM-YYYY.",
                             reply_markup=start_menu)


@router_for_add_locations.message(F.text == "📍 Локации")
async def show_locations(message: Message, state: FSMContext):
    keyboard_builder = ReplyKeyboardBuilder()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            'SELECT id, name FROM travels WHERE creator_id = ?', (message.from_user.id,)
        )
        travels = await cursor.fetchall()
    for travel_id, travel_name in travels:
        keyboard_builder.button(text=f"{travel_id} - {travel_name}")
    keyboard_builder.adjust(2)
    keyboard_markup = keyboard_builder.as_markup(resize_keyboard=True)
    await message.answer(
        "Выбери путешествие для просмотра локаций.\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
        reply_markup=keyboard_markup)
    await state.set_state(Location.show_locations_id)


@router_for_add_locations.message(Location.show_locations_id)
async def show_loc(message: Message, state: FSMContext):
    res = await get_travel_locations(message.text.split(' - ')[0])
    if not res:
        await message.answer('Локаций нет', reply_markup=start_menu)
        return
    for loc_id, location_name, visit_date in res:
        await state.update_data(travel_id=message.text.split(' - ')[0])
        await message.answer(
            f'📝Имя: {location_name}\n'
            f'⏰Дата: {visit_date}', reply_markup=location_control
        )
    await state.set_state(Location.location_none)



async def get_last_location_date(travel_id: int):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            'SELECT MAX(visit_date) FROM travel_locations WHERE travel_id = ?', (travel_id,)
        )
        row = await cursor.fetchone()
        if row[0]:
            last_visit_date = row[0]
            if last_visit_date:
                return datetime.datetime.strptime(last_visit_date, "%d-%m-%Y").date()
    return None


@router_for_add_locations.message(F.text == "❌ Удалить локацию")
@router_for_add_locations.message(Location.delete_location_travel_id)
async def delete_location_travel(message: Message, state: FSMContext):
    data = await state.get_data()
    travel_id = data.get("travel_id")
    location_builder = ReplyKeyboardBuilder()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            'SELECT location_name, visit_date FROM travel_locations WHERE travel_id = ?', (travel_id,)
        )
        locations = await cursor.fetchall()
    for location_name, visit_date in locations:
        location_builder.button(text=f"📍{location_name}: {visit_date}")
    location_builder.adjust(2)
    location_markup = location_builder.as_markup(resize_keyboard=True)
    await message.answer(
        "Выбери локацию, которую хочешь удалить", reply_markup=location_markup
    )
    await state.update_data(travel_id=travel_id)
    await state.set_state(Location.delete_location_location_name)


@router_for_add_locations.message(Location.delete_location_location_name)
async def delete_location_name(message: Message, state: FSMContext):
    data = await state.get_data()
    travel_id = data.get("travel_id")
    location_name = message.text.split(": ")[0]
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute(
            'DELETE FROM travel_locations WHERE travel_id = ? AND location_name = ?',
            (travel_id, location_name.split('📍')[1])
        )
        await db.commit()
    await message.answer(
        f"✅ Локация {location_name} из путешествия с ID {travel_id} успешно удалена", reply_markup=start_menu
    )
    await state.clear()


@router_for_add_locations.message(F.text == "☁️ Погода")
@router_for_add_locations.message(Command('view_weather'))
async def weather_location(message: Message, state: FSMContext):
    data = await state.get_data()
    travel_id = data.get("travel_id")
    location_builder = ReplyKeyboardBuilder()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            'SELECT location_name, visit_date FROM travel_locations WHERE travel_id = ?', (travel_id,)
        )
        locations = await cursor.fetchall()
    for location_name, visit_date in locations:
        location_builder.button(text=f"📍{location_name}: {visit_date}")
    location_builder.adjust(2)
    location_markup = location_builder.as_markup(resize_keyboard=True)
    await message.answer(
        "Выбери локацию", reply_markup=location_markup
    )
    await state.set_state(Location.location_name_weather)


@router_for_add_locations.message(Location.location_name_weather)
async def location_name_received(message: Message, state: FSMContext):
    location_name = message.text.split(': ')[0]
    visit_date = message.text.split(': ')[1]
    max_temp, min_temp, wind, condition = await get_weather.get_weather(location_name.split("📍")[1], visit_date)
    if not max_temp:
        await message.answer(
            f"К сожалению, предсказать погоду в {location_name} на {visit_date} не получилось", reply_markup=start_menu
        )
    else:
        if float(min_temp) < 0:
            await message.answer(
                 f'Погода в {location_name} на {visit_date}:\n\n'
                 f'🌡 Максимальная температура: {max_temp} °\n'
                 f'❄️ Минимальная температура: {min_temp} °\n'
                 f'🌪 Скорость ветра: {wind}\n'
                 f'☁️ Прогноз: {condition}', reply_markup=start_menu
            )
        else:
            await message.answer(
                f'Погода в {location_name} на {visit_date}:\n\n'
                f'🌡 Максимальная температура: {max_temp} °\n'
                f'☀️️ Минимальная температура: {min_temp} °\n'
                f'🌪 Скорость ветра: {wind}\n'
                f'☁️ Прогноз: {condition}', reply_markup=start_menu
            )
        await state.clear()
