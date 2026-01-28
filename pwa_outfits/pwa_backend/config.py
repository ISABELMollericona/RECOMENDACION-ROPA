"""
Configuración de la aplicación Flask PWA Outfit Recommender
"""
import os
from datetime import timedelta

class Config:
    """Configuración base"""
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'pwa-outfit-dev-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = 'sqlite:///outfits.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Weather API
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', 'default_key_needs_setup')
    WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/weather'
    
    # AI Model
    MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ai_models', 'model.h5')
    
    # CORS
    CORS_ORIGINS = ['*']
    
    # Cache
    CACHE_TIMEOUT = 3600

class DevelopmentConfig(Config):
    """Configuración de desarrollo"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configuración de producción"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Configuración de testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
