import aiosqlite
from aiogram import Router, F, Bot
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from app.keyboards.menu import start_menu, travels_menu
from .database_control.travel import get_travel_details
from .database_control.travel_members import add_member, is_user_exists


router_for_add_members = Router()


class Member(StatesGroup):
    add_member_to_travel = State()
    add_member_user_id = State()
    delete_memeber_travel = State()
    delete_memeber_user_id = State()


@router_for_add_members.message(F.text == "💌 Пригласить")
@router_for_add_members.message(Command("add_member"))
async def add_member_to_travel(message: Message, state: FSMContext):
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
        reply_markup=keyboard_markup
    )
    await state.set_state(Member.add_member_to_travel)


@router_for_add_members.message(Member.add_member_to_travel)
async def add_member_travel_id_received(message: Message, state: FSMContext):
    if not message.text.split(" - ")[0].isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id = int(message.text.split(" - ")[0])
        travel_id_, loc, members = await get_travel_details(travel_id, message.from_user.id)
        if not travel_id_:
            await message.answer(
                f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.")
        else:
            await message.answer("Введите ID пользователя, которого нужно добавить:\n"
                                 "Чтобы узнать ID пользователя перешли любое его сообщение боту @getmyid_bot")
            await state.update_data(travel_id=travel_id)
            await state.set_state(Member.add_member_user_id)


@router_for_add_members.message(Member.add_member_user_id)
async def add_member_user_id_is_received(message: Message, state: FSMContext, bot: Bot):
    if not message.text.isdigit():
        await message.answer(
            "❌ ID пользователя должно быть числом.\n"
            "Чтобы узнать ID пользователя перешли любое его сообщение боту @getmyid_bot"
        )
    else:
        user_id = int(message.text)
        await state.update_data(user_id=user_id)
        data = await state.get_data()
        await state.clear()
        res = is_user_exists(user_id)
        if not res:
            await message.answer(
                "🥺 Кажется, такого пользователя нет в наших базах. Напиши ему, чтобы присоединился"
            )
        else:
            await add_member(data.get("travel_id"), user_id)
            await message.answer(
                f"🎉 Пользователь успешно добавлен в путешествие",
                reply_markup=start_menu
            )

            await bot.send_message(
                chat_id=user_id,
                text=f"💌 Пользователь {message.from_user.username} пригласил тебя в свое путешествие!",
                reply_markup=start_menu
            )


async def find_travel_buddies(user_id, age):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        query = '''
            SELECT id, name, bio, age, city, user_id
            FROM users
            WHERE ABS(age - ?) <= 5
            AND user_id != ?
        '''

        cursor = await db.execute(query, (age, user_id))
        rows = await cursor.fetchall()

        travel_buddies = []
        for row in rows:
            user_info = {
                'user_id': row[-1],
                'name': row[1],
                'bio': row[2],
                'age': row[3],
                'city': row[4]
            }
            travel_buddies.append(user_info)

        return travel_buddies


@router_for_add_members.message(F.text == "🧩 Найти друга")
async def find_travel_friends(message: Message, state: FSMContext):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            "SELECT age FROM users WHERE user_id = ?", (message.from_user.id,)
        )
        age_row = await cursor.fetchone()  # Ожидаем выполнение корутины fetchone()
        age = age_row[0] if age_row else None  # Получаем возраст из кортежа, если он есть
    if age is not None:  # Проверяем, что возраст не равен None
        result = await find_travel_buddies(user_id=message.from_user.id, age=age)
        if not result:
            await message.answer(
                "Пользователей не найдено", reply_markup=start_menu
            )
        for i in result:
            await message.answer("Вот список друзей")
            ouput = f"👽Имя: {i.get('name')}\n🗓 Возраст: {i.get('age')}\n📍 Город: {i.get('city')}\n" \
                    f"✍️ О себе: {i.get('bio')}\n👩‍💻 ID: {i.get('user_id')}"
            await message.answer(ouput, reply_markup=travels_menu)
    else:
        await message.answer("Возраст пользователя не найден.")


@router_for_add_members.message(F.text == "❌ Удалить пользователя")
async def delete_member_from_travel(message: Message, state: FSMContext):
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
        "Выбери путешествие, из которого нужно удалить участника.\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
        reply_markup=keyboard_markup
    )
    await state.set_state(Member.delete_memeber_travel)


@router_for_add_members.message(Member.delete_memeber_travel)
async def delete_member_travel_id(message: Message, state: FSMContext):
    keyboard_builder_ = ReplyKeyboardBuilder()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            "SELECT users.name, users.user_id FROM users JOIN travel_members ON users.user_id = travel_members.user_id \
            WHERE travel_members.travel_id = ?", (message.text.split(" - ")[0])
        )
        result = await cursor.fetchall()
    if not result:
        await message.answer(
            'В путешествии нет ни одного участника', reply_markup=start_menu
        )
        return
    for name, user_id in result:
        keyboard_builder_.button(text=f"{name} - {user_id}")
    keyboard_builder_.adjust(2)
    keyboard_markup_ = keyboard_builder_.as_markup(resize_keyboard=True)
    await message.answer(
        "Выбери пользователя, которого нужно удалить из путешествия", reply_markup=keyboard_markup_
    )
    await state.update_data(travel_id=message.text.split(' - ')[0])
    await state.set_state(Member.delete_memeber_user_id)


@router_for_add_members.message(Member.delete_memeber_user_id)
async def delete_member_username(message: Message, state: FSMContext):
    user_id = message.text.split(' - ')[1]
    data = await state.get_data()
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('DELETE FROM travel_members WHERE travel_id = ? AND user_id = ?',
                         (data.get('travel_id'), user_id))
    await message.answer(f"Пользователь {message.text.split(' - ')[1]}", reply_markup=start_menu)
