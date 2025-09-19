import asyncio
from aiogram import Bot, Dispatcher
from .functions.user_profile import registartion, get_my_profile, edit_profile
from .functions.journey_control import make_note, create_journey, details_trip, add_location, add_members
from .functions.journey_control.routes import route_to_location
from .functions.journey_control.attractions import get_attr
import logging
from .config import TOKEN

logging.basicConfig(level=logging.INFO)


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    dp.include_routers(
        registartion.router_for_registration,
        edit_profile.router_for_editing_profile,
        get_my_profile.router_for_get_profile,
        create_journey.router_for_journeys,
        add_members.router_for_add_members,
        add_location.router_for_add_locations,
        make_note.router_for_make_note,
        details_trip.router_for_details_trip,
        route_to_location.router_for_routes,
        get_attr.route_for_attractions
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
