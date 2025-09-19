import aiohttp
from app.config import api_key


async def get_weather(location, date):
    url = f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={location}&dt={date}&lang=ru"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            data = await response.json()
            max_temp = data['forecast']['forecastday'][0]['day']['maxtemp_c']
            min_temp = data['forecast']['forecastday'][0]['day']['mintemp_c']
            wind = data['forecast']['forecastday'][0]['day']['maxwind_mph']
            condition = data['forecast']['forecastday'][0]['day']['condition']['text']
            return max_temp, min_temp, wind, condition
