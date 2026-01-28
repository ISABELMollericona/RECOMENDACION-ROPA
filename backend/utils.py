import os
import requests
from flask import current_app


def get_weather(lat, lon):
    """
    Obtiene el clima usando WeatherAPI si `WEATHERAPI_KEY` está presente,
    de lo contrario usa OpenWeatherMap si `OPENWEATHER_API_KEY` está presente.
    Devuelve diccionario con `temp`, `feels_like`, `condition`, `description`.
    """
    # Preferir WeatherAPI (usuario ha provisto clave)
    w_api_key = os.getenv('WEATHERAPI_KEY')
    if w_api_key:
        url = f'https://api.weatherapi.com/v1/current.json?key={w_api_key}&q={lat},{lon}&aqi=no'
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        current = data.get('current', {})
        condition = current.get('condition', {})
        weather = {
            'temp': current.get('temp_c'),
            'feels_like': current.get('feelslike_c'),
            'condition': condition.get('text'),
            'description': condition.get('text')
        }
        return weather

    # Fallback a OpenWeatherMap
    ow_key = os.getenv('OPENWEATHER_API_KEY')
    if ow_key:
        url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={ow_key}'
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        weather = {
            'temp': data['main']['temp'],
            'feels_like': data['main'].get('feels_like'),
            'condition': data['weather'][0]['main'],
            'description': data['weather'][0]['description']
        }
        return weather

    raise RuntimeError('No weather API key set (WEATHERAPI_KEY or OPENWEATHER_API_KEY)')
