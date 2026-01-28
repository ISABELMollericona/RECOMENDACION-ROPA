"""
Configuración de la aplicación Flask PWA
"""
import os
from datetime import timedelta

class Config:
    """Configuración base"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///data.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # JWT
    JWT_EXPIRATION_HOURS = 24
    
    # PWA
    PWA_NAME = 'Outfit Recommender'
    PWA_SHORT_NAME = 'Outfit AI'
    PWA_DESCRIPTION = 'Recomendador inteligente de outfits impulsado por IA'
    PWA_THEME_COLOR = '#2196F3'
    PWA_BACKGROUND_COLOR = '#ffffff'

class DevelopmentConfig(Config):
    """Configuración de desarrollo"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """Configuración de producción"""
    DEBUG = False
    TESTING = False
    
    # Asegurar que la base de datos y secret key están configurados
    @classmethod
    def init_app(cls, app):
        if not os.getenv('SECRET_KEY'):
            raise ValueError('SECRET_KEY no está configurada')
        if not os.getenv('DATABASE_URL'):
            raise ValueError('DATABASE_URL no está configurada')

class TestingConfig(Config):
    """Configuración de testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Seleccionar configuración según entorno
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
