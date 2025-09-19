from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message
import aiosqlite
from app.keyboards import menu

router_for_get_profile = Router()


@router_for_get_profile.message(F.text == "👽 Я")
@router_for_get_profile.message(Command('me', "my_profile", "profile"))
async def get_my_profile(message: Message):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        exists = await db.execute('SELECT id FROM users WHERE user_id = ?', (message.from_user.id,))
        exists = await exists.fetchone()

        if not exists:
            await message.answer("🥺 Ты еще не зарегистрирован. Отправь мне /start чтобы начать")
        else:
            profile = await db.execute('''
                SELECT name, age, city, bio FROM users WHERE user_id = ?
            ''', (message.from_user.id,))
            profile = await profile.fetchone()
            name, age, city, bio = profile
            output_string = f"👽Имя: {name}\n🗓 Возраст: {age}\n📍 Город: {city}\n✍️ О себе: {bio}"
            await message.answer(output_string, reply_markup=menu.profile_menu)
