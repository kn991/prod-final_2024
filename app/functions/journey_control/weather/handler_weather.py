# import aiosqlite
# from aiogram import Router, F
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
# from aiogram.types import Message
# from aiogram.filters import Command
# from aiogram.utils.keyboard import ReplyKeyboardBuilder
# import datetime
#
# from app.keyboards.menu import start_menu
# from . import get_weather
# from ..database_control import travel_locations, travel
#
#
# router_for_weather = Router()
#
#
# class Weather(StatesGroup):
#     travel = State()
#     location = State()
#
#
# @router_for_weather.message(F.text == "☁️ Погода")
# @router_for_weather.message(Command("view_weather"))
# async def weather_view(message: Message, state: FSMContext):
#     keyboard_builder = ReplyKeyboardBuilder()
#     async with aiosqlite.connect('app/instance/travels.db') as db:
#         cursor = await db.execute(
#             'SELECT id, name FROM travels WHERE creator_id = ?', (message.from_user.id,)
#         )
#         travels = await cursor.fetchall()
#     for travel_id, travel_name in travels:
#         keyboard_builder.button(text=f"{travel_id} - {travel_name}")
#     keyboard_builder.adjust(2)
#     keyboard_markup = keyboard_builder.as_markup(resize_keyboard=True)
#     await message.answer(
#         "Выбери путешествие, для которого хочешь посмотреть погоду.\n"
#         "Чтобы посмотреть информацию о своих путешествиях отправь мне /view_travels или нажми на Путешествия",
#         reply_markup=keyboard_markup
#     )
#     await state.set_state(Weather.travel)
#
#
# @router_for_weather.message(Weather.travel)
# async def travel_id_received(message: Message, state: FSMContext):
#     if not message.text.split(' - ')[0].isdigit():
#         await message.answer(
#             '❌ ID путешествия должно быть числом. Введи число'
#         )
#     else:
#         travel_id = int(message.text.split(' - ')[0])
#         travel_id_, loc, members = await travel.get_travel_details(travel_id, message.from_user.id)
#         if not travel_id_:
#             await message.answer(
#                 f"❌ Путешествие с ID {travel_id} не найдено. Пожалуйста, введите существующий ID путешествия.")
#         else:
#             await state.update_data(travel_id=travel_id)
#             location_builder = ReplyKeyboardBuilder()
#             async with aiosqlite.connect('app/instance/travels.db') as db:
#                 cursor = await db.execute(
#                     'SELECT location_name, visit_date FROM travel_locations WHERE travel_id = ?', (travel_id,)
#                 )
#                 locations = await cursor.fetchall()
#             for location_name, visit_date in locations:
#                 location_builder.button(text=f"📍{location_name}: {visit_date}")
#             location_builder.adjust(2)
#             location_markup = location_builder.as_markup(resize_keyboard=True)
#             await message.answer(
#                 "✅ Отлично! Теперь выбери локации", reply_markup=location_markup
#             )
#             await state.set_state(Weather.location)
#
#
# @router_for_weather.message(Weather.location)
# async def location_name_received(message: Message, state: FSMContext):
#     location_name = message.text.split(': ')[0]
#     visit_date = message.text.split(': ')[1]
#     date = await convert_date_format(date_str=visit_date)
#     max_temp, min_temp, wind, condition = await get_weather.get_weather(location_name, date)
#     if max_temp:
#         await message.answer(
#             f"К сожалению, предсказать погоду в {location_name} на {visit_date} не получилось", reply_markup=start_menu
#         )
#     else:
#         await message.answer(
#              f'Погода в {location_name} на {visit_date}:\n\n'
#              f'🌡 Максимальная температура: {max_temp} °\n'
#              f'❄️ Минимальная температура: {min_temp} °\n'
#              f'🌪 Скорость ветра: {wind}\n'
#              f'☁️ Прогноз: {condition}', reply_markup=start_menu
#         )
#         await state.clear()
#
#
# async def convert_date_format(date_str, current_format='%d-%m-%Y', target_format='%Y-%m-%d'):
#     # Преобразовываем строку даты в объект datetime
#     date_obj = datetime.datetime.strptime(date_str, current_format)
#     # Форматируем дату в строку с желаемым форматом
#     return date_obj.strftime(target_format)
