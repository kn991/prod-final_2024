import datetime
from aiogram import Router, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove
from .database_control.travel import create_travel, get_travels
from app.keyboards.menu import travels_menu, start_menu


router_for_journeys = Router()


class CreateTravel(StatesGroup):
    name = State()
    description = State()
    start_date = State()
    end_date = State()


@router_for_journeys.message(F.text == "💡 Создать")
@router_for_journeys.message(Command("create_travel", "new_travel"))
async def create_travel_handler(message: Message, state: FSMContext):
    await message.answer('Введи название путешествия. Оно должно быть уникальным', reply_markup=ReplyKeyboardRemove())
    await state.set_state(CreateTravel.name)


@router_for_journeys.message(CreateTravel.name)
async def name_received(message: Message, state: FSMContext):
    if await is_travel_name_unique(message.text, message.from_user.id):
        await state.update_data(name=message.text)
        await message.answer(
            '✅ Супер! Теперь введи краткое описание путешествия: '
        )
        await state.set_state(CreateTravel.description)
    else:
        await message.answer(
            "❌ Путешествие с таким названием уже существует. Пожалуйста, введи другое название",
            reply_markup=ReplyKeyboardRemove()
        )


@router_for_journeys.message(CreateTravel.description)
async def description_received(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer(
        '✅ Отлично! Теперь введи дату начала путешествия в формате DD-MM-YYYY:',
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(CreateTravel.start_date)


@router_for_journeys.message(CreateTravel.start_date)
async def start_date_received(message: Message, state: FSMContext):
    try:
        start_date = datetime.datetime.strptime(message.text, "%d-%m-%Y").date()
        if start_date < datetime.datetime.now().date():
            await message.answer(
                "❌ Дата начала путешествия не может быть в прошлом.\n"
                "Пожалуйста, введи корректную дату начала путешествия."
            )
        await state.update_data(start_date=start_date)
        await message.answer("✅ Круто! Теперь введи дату окончания путешествия в формате DD-MM-YYYY:",
                             reply_markup=ReplyKeyboardRemove())
        await state.set_state(CreateTravel.end_date)
    except ValueError:
        await message.answer("❌ Некорректный формат даты. Пожалуйста, введи дату в формате DD-MM-YYYY",
                             reply_markup=ReplyKeyboardRemove())


@router_for_journeys.message(CreateTravel.end_date)
async def end_date_received(message: Message, state: FSMContext):
    try:
        end_date = datetime.datetime.strptime(message.text, "%d-%m-%Y").date()
        data = await state.get_data()
        start_date = data.get('start_date')
        if end_date <= start_date:
            await message.answer(
                "❌ Дата окончания путешествия должна быть позже даты начала путешествия.\n"
                "Пожалуйста, введите корректную дату окончания путешествия.")
            return
        await state.update_data(end_date=end_date)
        data = await state.get_data()
        await state.clear()
        travel_id = await create_travel(
            data.get("name"), data.get("description"), data.get("start_date"), data.get("end_date"), message.from_user.id
        )
        await message.answer(f"✅ Путешествие \"{data['name']}\" успешно создано с ID {travel_id}",
                             reply_markup=start_menu)
    except ValueError:
        await message.answer("❌ Некорректный формат даты. Пожалуйста, введи дату в формате DD-MM-YYYY.",
                             reply_markup=ReplyKeyboardRemove())


@router_for_journeys.message(F.text == "🧳 Путешествия")
@router_for_journeys.message(Command("view_travels"))
async def view_travels(message: Message, state: FSMContext):
    await state.clear()
    travels = await get_travels(message.from_user.id)
    if travels:
        for travel in travels:
            await message.answer(
                f"📍ID: {travel[0]}\n📝 Название: {travel[1]}\n📊 Описание: {travel[2]}\n"
                f"⏰ Дата начала: {travel[3]}\n⌛️Дата конца: {travel[4]}",
                reply_markup=travels_menu
            )
    else:
        await message.answer("Пока что нет созданных путешествий", reply_markup=travels_menu)


async def is_travel_name_unique(name: str, creator_id) -> bool:
    travels = await get_travels(user_id=creator_id)
    travel_names = [travel[1] for travel in travels]
    return name not in travel_names
