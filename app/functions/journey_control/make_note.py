import os

import aiosqlite
from aiogram import F, Router, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from aiogram.types import FSInputFile

from app.functions.journey_control.database_control.travel_members import is_user_exists
from app.keyboards.menu import notes_menu, start_menu

router_for_make_note = Router()


class File(StatesGroup):
    save_file_to_travel = State()
    saving_file = State()


class Get_File(StatesGroup):
    travel_id = State()
    note_name = State()


@router_for_make_note.message(F.text == "💡 Создать заметку")
@router_for_make_note.message(Command("make_note", "create_note"))
async def save_file_to_travel(message: Message, state: FSMContext):
    await message.answer(
        "Ты можешь сохранять фотографии в качестве заметок к путешествию! Например, билеты или яркие моменты\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия\n",
        reply_markup=ReplyKeyboardRemove()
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
    await state.set_state(File.save_file_to_travel)


@router_for_make_note.message(File.save_file_to_travel)
async def save_file_travel_id_received(message: Message, state: FSMContext):
    if not message.text.split(' - ')[0].isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id = int(message.text.split(' - ')[0])
        res = is_user_exists(message.from_user.id)
        if not res:
            await message.answer(
                f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.", reply_markup=start_menu)
        else:
            await message.answer("Отправьте фото для сохранения и обязательно укажите описание при отправке:", reply_markup=ReplyKeyboardRemove())
            await state.update_data(travel_id=travel_id)
            await state.set_state(File.saving_file)


@router_for_make_note.message(File.saving_file, F.photo)
async def save_photo(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    travel_id = data.get("travel_id")
    caption = message.caption
    file_id = message.photo[-1].file_id
    file = await bot.get_file(file_id)
    file_path = file.file_path
    os.makedirs(f"files/{message.from_user.id}/travels/{travel_id}", exist_ok=True)
    await bot.download_file(
        file_path=file_path,
        destination=f"files/{message.from_user.id}/travels/{travel_id}/{caption}.png"
    )
    await message.answer(f"✅ Файл '{caption}' успешно сохранен в путешествие с ID {travel_id}", reply_markup=start_menu)
    await state.clear()


@router_for_make_note.message(F.text == "📝 Заметки")
async def notes_kb(message: Message, state: FSMContext):
    await message.answer(
        "Управление заметками",
        reply_markup=notes_menu
    )


@router_for_make_note.message(F.text == "✍️ Мои заметки")
@router_for_make_note.message(Command("get_notes", "get_note"))
async def get_photos(message: Message, state: FSMContext, bot: Bot):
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
        "Выбери путешествие.\n"
        "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels",
        reply_markup=keyboard_markup
    )
    await state.set_state(Get_File.travel_id)


@router_for_make_note.message(Get_File.travel_id)
async def choose_note(message: Message, state: FSMContext):
    if not message.text.split(' - ')[0].isdigit():
        await message.answer(
            '❌ ID путешествия должно быть числом. Введи число'
        )
    else:
        travel_id = message.text.split(' - ')[0]
        folder_path = f"files/{message.from_user.id}/travels/{travel_id}"
        await state.update_data(travel_id=travel_id)
        if not os.path.exists(folder_path):
            await message.answer("🙅‍ ️Для этого путешествия нет сохраненных заметок", reply_markup=start_menu)
            await state.clear()
            return
        files = os.listdir(folder_path)
        if files:
            keyboard_builder = ReplyKeyboardBuilder()
            for file_name in files:
                keyboard_builder.button(text=file_name)
            keyboard_builder.adjust(2)
            keyboard_markup = keyboard_builder.as_markup(resize_keyboard=True)
            await message.answer(f"📝 Список заметок для путешествия", reply_markup=keyboard_markup)
            await message.answer(
                "Выбери заметку, которую хочешь получить"
            )
            await state.set_state(Get_File.note_name)
        else:
            await message.answer("🙅 В данном путешествии пока нет сохраненных заметок.", reply_markup=start_menu)


@router_for_make_note.message(Get_File.note_name)
async def send_note(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    travel_id = data.get("travel_id")
    file_path = f"files/{message.from_user.id}/travels/{travel_id}/{message.text}"
    if not os.path.exists(file_path):
        await message.answer("🙅 Заметки с таким названием нет")
        await state.clear()
        return
    else:
        await bot.send_photo(
            chat_id=message.from_user.id,
            photo=FSInputFile(file_path),
            reply_markup=start_menu
        )

