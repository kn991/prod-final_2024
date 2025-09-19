import datetime

import aiosqlite
from aiogram import Router, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from .database_control.travel import get_travel_details, get_travels, edit_travel
from app.keyboards.menu import start_menu, travels_menu
from ...keyboards.trips_edit import edit_trip

router_for_details_trip = Router()


class Travel_details(StatesGroup):
    view_travel_details = State()
    edit_travel_id = State()
    edit_travel_name = State()
    edit_travel_among = State()
    edit_travel_about = State()
    edit_travel_start_date = State()
    edit_travel_end_date = State()


@router_for_details_trip.message(F.text == "👀 Детали")
@router_for_details_trip.message(Command("view_travel_details", "travel_details"))
async def view_travel_details(message: Message, state: FSMContext):
    await message.answer(
        "Введите ID путешествия, чтобы увидеть его детали:\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
        reply_markup=start_menu
    )
    await state.set_state(Travel_details.view_travel_details)


@router_for_details_trip.message(Travel_details.view_travel_details)
async def view_travel_details_received(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id = int(message.text)
        travel_id_, loc, members = await get_travel_details(travel_id, message.from_user.id)
        if not travel_id_:
            await message.answer(
                f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.")
        else:
            details = get_travel_details(travel_id, message.from_user.id)
            if details:
                await message.answer(
                    f"📝Название: {details['name']}\n📊Описание: {details['description']}\n"
                    f"⏰Начало: {details['start_date']}\n⌛️Конец: {details['end_date']}",
                    reply_markup=travels_menu
                )
            else:
                await message.answer("❌ Путешествие с указанным ID не найдено.")
            await state.clear()


@router_for_details_trip.message(F.text == "✍️ Изменить")
@router_for_details_trip.message(Command("edit_travel"))
async def edit_travel_handler(message: Message, state: FSMContext):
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
        "Выбери путешествие, которое хочешь изменить.\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
        reply_markup=keyboard_markup)
    await state.set_state(Travel_details.edit_travel_id)


@router_for_details_trip.message(Travel_details.edit_travel_id)
async def edit_travel_id_received(message: Message, state: FSMContext):
    travel_id = message.text.split(' - ')[0]
    await state.update_data(travel_id=travel_id)
    if not message.text.split(' - ')[0].isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id_, loc, members = await get_travel_details(travel_id, message.from_user.id)
        if not travel_id_:
            await message.answer(
                f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.")
        else:
            await state.update_data(travel_id=travel_id)
            await message.answer(
                "Что хочешь поменять?", reply_markup=edit_trip
            )
            await state.set_state(Travel_details.edit_travel_among)


@router_for_details_trip.message(Travel_details.edit_travel_among, F.text == "📝 Название")
async def edit_travel_name_choiced(message: Message, state: FSMContext):
    await message.answer(
        "Напиши новое имя для путешествия. Не забудь, что оно должно быть уникальным",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Travel_details.edit_travel_name)


@router_for_details_trip.message(Travel_details.edit_travel_name)
async def edit_travel_name_received(message: Message, state: FSMContext):
    if await is_travel_name_unique(message.text, message.from_user.id):
        await state.update_data(name=message.text)
        data = await state.get_data()
        travel_id = data.get("travel_id")
        new_name = message.text
        await message.answer(f"✅ Название путешествия с ID {travel_id} успешно изменено на \"{new_name}\"",
                             reply_markup=start_menu)
        await edit_travel(travel_id, name=new_name)
        await state.clear()
    else:
        await message.answer(
            "❌ Путешествие с таким названием уже существует. Пожалуйста, введи другое название",
            reply_markup=ReplyKeyboardRemove()
        )


async def is_travel_name_unique(name: str, user_id) -> bool:
    travels = await get_travels(user_id=user_id)
    travel_names = [travel[1] for travel in travels]
    return name not in travel_names


@router_for_details_trip.message(Travel_details.edit_travel_among, F.text == "📊 Описание")
async def edit_travel_about_choiced(message: Message, state: FSMContext):
    await message.answer(
        "Введи новое описание для локации", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Travel_details.edit_travel_about)


@router_for_details_trip.message(Travel_details.edit_travel_about)
async def edit_travel_about(message: Message, state: FSMContext):
    data = await state.get_data()
    travel_id = data.get('travel_id')
    new_about = message.text
    await edit_travel(travel_id, description=new_about)
    await message.answer(
        "✅ Описание путешествие успешно изменено", reply_markup=start_menu
    )


@router_for_details_trip.message(Travel_details.edit_travel_among, F.text == "⏰ Дата начала")
async def edit_travel_start_date_choiced(message: Message, state: FSMContext):
    await message.answer(
        "Введи дату начала путешествия в формате DD-MM-YYYY:", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Travel_details.edit_travel_start_date)


@router_for_details_trip.message(Travel_details.edit_travel_start_date)
async def edit_travel_start_date(message: Message, state: FSMContext):
    try:
        data = await state.get_data()
        travel_id = data.get('travel_id')
        start_date = datetime.datetime.strptime(message.text, "%d-%m-%Y").date()
        if start_date < datetime.datetime.now().date():
            await message.answer(
                "❌ Дата начала путешествия не может быть в прошлом.\n"
                "Пожалуйста, введи корректную дату начала путешествия.",
            )
        await message.answer(
            "✅ Дата начала успешно изменена", reply_markup=start_menu
        )
        await edit_travel(travel_id=travel_id, start_date=start_date)
    except ValueError:
        await message.answer("❌ Некорректный формат даты. Пожалуйста, введи дату в формате DD-MM-YYYY",
                             reply_markup=ReplyKeyboardRemove())


@router_for_details_trip.message(Travel_details.edit_travel_among, F.text == "⌛️ Дата окончания")
async def edit_travel_end_date_choiced(message: Message, state: FSMContext):
    await message.answer(
        "Введи дату окончания путешествия в формате DD-MM-YYYY", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Travel_details.edit_travel_end_date)


@router_for_details_trip.message(Travel_details.edit_travel_end_date)
async def edit_travel_end_date(message: Message, state: FSMContext):
    try:
        data = await state.get_data()
        travel_id = data.get('travel_id')
        end_date = datetime.datetime.strptime(message.text, "%d-%m-%Y").date()
        data = await state.get_data()
        start_date = data.get('start_date')
        if end_date <= start_date:
            await message.answer(
                "❌ Дата окончания путешествия должна быть позже даты начала путешествия.\n"
                "Пожалуйста, введите корректную дату окончания путешествия.")
        await message.answer(
            "✅ Дата окончания успешно изменена", reply_markup=start_menu
        )
        await edit_travel(travel_id=travel_id, end_date=end_date)
    except ValueError:
        await message.answer("❌ Некорректный формат даты. Пожалуйста, введи дату в формате DD-MM-YYYY.",
                             reply_markup=ReplyKeyboardRemove())
