from aiogram import F, Router
from geopy import Nominatim
from app.keyboards.menu import start_menu
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command


router_for_routes = Router()


class Routes(StatesGroup):
    start_location = State()
    finish_location = State()


@router_for_routes.message(F.text == "🚙 Маршрут")
@router_for_routes.message(Command("create_route"))
async def create_route(message: Message, state: FSMContext):
    await state.set_state(Routes.start_location)
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='📍 Поделиться местоположением', request_location=True)]],
        resize_keyboard=True
    )
    await message.answer('📍 Поделись геопозицией', reply_markup=keyboard)


@router_for_routes.message(Routes.finish_location)
async def finish_loc(message: Message, state: FSMContext):
    data = await state.get_data()
    start_coords = data.get("lat") + data.get("lon")
    end_location = message.location.latitude + message.location.longitude
    url = f"https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&route={start_coords};{end_location}"
    await message.answer(
        f"Вот маршрут: {url}", reply_markup=start_menu
    )


@router_for_routes.message(F.location, Routes.start_location)
async def handle_location(message: Message, state: FSMContext):
    geolocator = Nominatim(user_agent="my_geocoder")
    lat, lon = message.location.latitude, message.location.longitude
    await state.update_data(lat=lat, lon=lon)
    await message.answer('Теперь поделись локацией места, до которого ты хочешь добраться',
                         reply_markup=ReplyKeyboardRemove())
    await state.set_state(Routes.finish_location)
