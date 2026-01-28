"""
Servicio de clima y localización
"""
import requests
import logging
from datetime import datetime
from flask import current_app

logger = logging.getLogger(__name__)

class WeatherService:
    """Gestiona las consultas de clima"""
    
    @staticmethod
    def get_weather(lat, lon):
        """
        Obtiene el clima actual desde OpenWeatherMap
        
        Args:
            lat (float): Latitud
            lon (float): Longitud
            
        Returns:
            dict: Información del clima
        """
        try:
            api_key = current_app.config['WEATHER_API_KEY']
            if api_key == 'default_key_needs_setup':
                logger.warning('Weather API key not configured')
                return WeatherService._get_mock_weather()
            
            url = current_app.config['WEATHER_API_URL']
            params = {
                'lat': lat,
                'lon': lon,
                'appid': api_key,
                'units': 'metric'  # Celsius
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            weather_data = {
                'temperature': round(data['main']['temp'], 1),
                'feels_like': round(data['main']['feels_like'], 1),
                'humidity': data['main']['humidity'],
                'condition': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'wind_speed': round(data['wind']['speed'], 1),
                'cloudiness': data['clouds']['all'],
                'timestamp': datetime.utcnow().isoformat(),
                'location': {
                    'lat': data['coord']['lat'],
                    'lon': data['coord']['lon'],
                    'name': f"{data['name']}, {data['sys']['country']}"
                }
            }
            
            return weather_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f'Weather API error: {str(e)}')
            return WeatherService._get_mock_weather()
        except Exception as e:
            logger.error(f'Unexpected error getting weather: {str(e)}')
            return WeatherService._get_mock_weather()
    
    @staticmethod
    def _get_mock_weather():
        """Retorna datos de clima simulados para testing"""
        return {
            'temperature': 22,
            'feels_like': 21,
            'humidity': 65,
            'condition': 'Partly Cloudy',
            'description': 'partly cloudy',
            'wind_speed': 3.5,
            'cloudiness': 40,
            'timestamp': datetime.utcnow().isoformat(),
            'location': {
                'lat': 40.7128,
                'lon': -74.0060,
                'name': 'New York, US'
            },
            'mock': True
        }
    
    @staticmethod
    def classify_weather_condition(condition, temp, humidity):
        """
        Clasifica el tipo de clima para recomendaciones
        
        Args:
            condition (str): Condición del clima
            temp (float): Temperatura
            humidity (float): Humedad
            
        Returns:
            dict: Clasificación del clima
        """
        condition_lower = condition.lower()
        
        weather_type = 'mild'
        recommendations = []
        
        # Clasificar por temperatura
        if temp <= 0:
            weather_type = 'freezing'
            recommendations.append('abrigo')
            recommendations.append('gorro')
        elif temp <= 10:
            weather_type = 'cold'
            recommendations.append('abrigo')
            recommendations.append('suéter')
        elif temp >= 28:
            weather_type = 'hot'
            recommendations.append('camiseta')
            recommendations.append('pantalón corto')
        else:
            weather_type = 'mild'
        
        # Ajustar por condición
        if 'rain' in condition_lower or 'lluvia' in condition_lower:
            weather_type = 'rainy'
            recommendations.append('impermeable')
            recommendations.append('zapatos')
        elif 'storm' in condition_lower or 'tormenta' in condition_lower:
            weather_type = 'stormy'
            recommendations.append('impermeable')
        elif 'snow' in condition_lower or 'nieve' in condition_lower:
            weather_type = 'snowy'
            recommendations.append('botas')
            recommendations.append('abrigo')
        
        # Ajustar por humedad
        if humidity > 80:
            recommendations.append('transpirable')
        
        return {
            'type': weather_type,
            'temperature': temp,
            'condition': condition,
            'humidity': humidity,
            'recommended_items': list(set(recommendations))  # Eliminar duplicados
        }
