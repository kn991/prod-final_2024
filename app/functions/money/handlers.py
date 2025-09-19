from aiogram import F, Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from ...keyboards.menu import start_menu
from ..journey_control.database_control.travel import get_travel_details
import aiosqlite


router_for_money = Router()


class Money(StatesGroup):
    travel_id = State()
    user_name = State()
    amount = State()


@router_for_money.message(Command("money"))
async def money_start(message: Message, state: FSMContext):
    await message.answer(
        "Я могу делить счет между участниками путешествия. Введи ID путешествия:", reply_markup=start_menu
    )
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
        "Выбери путешествие, в которое нужно добавить участника.\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
        reply_markup=keyboard_markup)
    await state.set_state(Money.travel_id)


@router_for_money.message(Money.travel_id)
async def travel_id_money(message: Message, state: FSMContext):
    if not message.text.split(' - ')[0].isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id = int(message.text.split(' - ')[0])
        travel_id_, loc, members = await get_travel_details(travel_id, message.from_user.id)
        if not travel_id_:
            await message.answer(
                f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.")
        else:
            await state.update_data(travel_id=travel_id)
            members = await get_travel_members(travel_id=travel_id)
            for user_id, name in members:
                await message.answer(
                    "Вот участники путешествия\n"
                    f"user_id: {user_id}\n"
                    f"name: {name}"
                )
            await message.answer(
                "✅ Отлично! Введи имя участника путешествия:"
            )
            await state.set_state(Money.user_name)


async def get_travel_members(travel_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        # Выполняем SQL-запрос с использованием JOIN для объединения таблиц
        async with db.execute('''
            SELECT users.user_id, users.name
            FROM users
            JOIN travel_members ON users.id = travel_members.user_id
            WHERE travel_members.travel_id = ?
        ''', (travel_id,)) as cursor:
            # Получаем все строки результата
            rows = await cursor.fetchall()
            return rows


@router_for_money.message(Money.user_name)
async def user_name_money(message: Message, state: FSMContext):
    user_name = message.text
    user_id_ = 0
    data = await state.get_data()
    exists = await get_travel_members(data.get("travel_id"))
    for user_id, name in exists:
        if user_name == name:
            user_id_ = user_id
            break
    if user_id_ == 0:
        await message.answer(
            "Такого пользователя нет в путешествии. Введи другое", reply_markup=start_menu
        )
    else:
        await message.answer(
            "Введи сумму этого участника"
        )
        await state.update_data(user_name=user_name)
        await state.update_data(user_id=user_id_)
        await state.set_state(Money.amount)


@router_for_money.message(Money.amount)
async def amount_money(message: Message, state: FSMContext):
    amount = float(message.text)
