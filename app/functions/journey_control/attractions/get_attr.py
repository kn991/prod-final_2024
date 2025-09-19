import aiofiles
import aiohttp
from aiogram import F, Router
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from deep_translator import GoogleTranslator

from app.keyboards.menu import start_menu

route_for_attractions = Router()


class Attr(StatesGroup):
    name = State()


class Cafe(StatesGroup):
    name = State()


@route_for_attractions.message(F.text == "👓 Интересные места")
@route_for_attractions.message(Command("get_attractions"))
async def attrcations(message: Message, state: FSMContext):
    await message.answer(
        "Введи имя локации (города) в Родительном падеже (например, Москвы)", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Attr.name)


@route_for_attractions.message(Attr.name)
async def result_send(message: Message, state: FSMContext):
    async with aiofiles.open("result.txt", "r") as file:
        cnt = 0
        found = False
        async for line in file:
            if cnt == 5:
                break
            if line.split(":")[0] == message.text:
                found = True
                cnt += 1
                await message.answer(f"{line.split(':')[1]}")
        if not found:
            await message.answer(
                "Достопримечательности для этого города не найдены", reply_markup=start_menu
            )


@route_for_attractions.message(F.text == "☕️ Кафе и рестораны")
async def get_name_of_city(message: Message, state: FSMContext):
    await message.answer(
        "Введи имя локации (города)", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Cafe.name)


@route_for_attractions.message(Cafe.name)
async def process_city(message: Message):
    to_translate = message.text
    city_name = GoogleTranslator(source='auto', target='en').translate(to_translate)
    cafes_and_restaurants = await get_cafes_and_restaurants(city_name)
    if cafes_and_restaurants:
        response = "Список кафе и ресторанов в городе {}:\n".format(city_name)
        for place in cafes_and_restaurants:
            response += f"- Название: {place['display_name']}\n"
            if 'lat' in place and 'lon' in place:
                response += f"  Координаты: {place['lat']}, {place['lon']}\n"
            response += "\n"
        await message.answer(response, reply_markup=start_menu)

    else:
        await message.answer("Кафе и рестораны в указанном городе не найдены.")


async def get_cafes_and_restaurants(city_name):
    url = f'https://nominatim.openstreetmap.org/search.php?q={city_name}&format=json&addressdetails=1&limit=10&tag=amenity:cafe+OR+amenity:restaurant'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            data = await resp.json()
            return data
