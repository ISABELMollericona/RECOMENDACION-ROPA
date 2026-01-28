"""
Modelos de base de datos SQLite para la PWA de Outfits
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Garment(db.Model):
    """Modelo para prendas de ropa"""
    __tablename__ = 'garments'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False, unique=True)
    image_path = db.Column(db.String(500), nullable=False)
    
    # Clasificación automática por IA
    garment_type = db.Column(db.String(50), nullable=False)  # camisa, pantalón, zapato, etc
    color = db.Column(db.String(50), nullable=False)  # rojo, azul, negro, etc
    style = db.Column(db.String(50), nullable=False)  # casual, formal, deportivo
    season = db.Column(db.String(50), default='all-season')  # verano, invierno, primavera, otoño
    
    # Metadata
    ai_confidence = db.Column(db.Float, default=0.0)  # Confianza de la clasificación IA
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_used = db.Column(db.DateTime, nullable=True)
    usage_count = db.Column(db.Integer, default=0)
    
    # Relaciones
    outfit_items = db.relationship('OutfitItem', backref='garment', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'image_path': self.image_path,
            'type': self.garment_type,
            'color': self.color,
            'style': self.style,
            'season': self.season,
            'confidence': self.ai_confidence,
            'created_at': self.created_at.isoformat(),
            'usage_count': self.usage_count
        }

class Outfit(db.Model):
    """Modelo para combinaciones de outfits recomendadas"""
    __tablename__ = 'outfits'
    
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    date = db.Column(db.Date, nullable=False, unique=True)  # Un outfit por día
    
    # Clima en que fue generado el outfit
    weather_temp = db.Column(db.Float, nullable=False)
    weather_condition = db.Column(db.String(100), nullable=False)  # lluvia, nublado, soleado
    weather_humidity = db.Column(db.Float, nullable=True)
    
    # Ubicación
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    location_name = db.Column(db.String(255), nullable=True)
    
    # Score de la IA
    outfit_score = db.Column(db.Float, default=0.0)  # Score 0-100
    explanation = db.Column(db.Text, nullable=True)  # Explicación de por qué recomienda esto
    
    # Feedback del usuario
    user_feedback = db.Column(db.String(50), default='pending')  # like, dislike, pending
    feedback_timestamp = db.Column(db.DateTime, nullable=True)
    
    # Relaciones
    items = db.relationship('OutfitItem', backref='outfit', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'weather': {
                'temp': float(self.weather_temp) if self.weather_temp is not None else 20.0,
                'condition': str(self.weather_condition) if self.weather_condition else 'Unknown',
                'humidity': float(self.weather_humidity) if self.weather_humidity is not None else 50.0,
                'wind_speed': 0.0
            },
            'location': {
                'latitude': float(self.latitude) if self.latitude is not None else -16.5,
                'longitude': float(self.longitude) if self.longitude is not None else -68.15,
                'name': str(self.location_name) if self.location_name else 'Default'
            },
            'score': float(self.outfit_score) if self.outfit_score is not None else 0.0,
            'explanation': str(self.explanation) if self.explanation else '',
            'feedback': str(self.user_feedback) if self.user_feedback else 'pending',
            'items': [item.to_dict() for item in self.items]  # type: ignore
        }

class OutfitItem(db.Model):
    """Modelo para items dentro de un outfit"""
    __tablename__ = 'outfit_items'
    
    id = db.Column(db.Integer, primary_key=True)
    outfit_id = db.Column(db.Integer, db.ForeignKey('outfits.id'), nullable=False)
    garment_id = db.Column(db.Integer, db.ForeignKey('garments.id'), nullable=False)
    
    # Razón de inclusión
    reason = db.Column(db.Text, nullable=True)  # Por qué se incluyó esta prenda
    
    def to_dict(self):
        return {
            'id': self.id,
            'garment': self.garment.to_dict(),  # type: ignore
            'reason': self.reason
        }

class WeatherHistory(db.Model):
    """Modelo para historial de clima"""
    __tablename__ = 'weather_history'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    temperature = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(100), nullable=False)
    humidity = db.Column(db.Float, nullable=True)
    wind_speed = db.Column(db.Float, nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        return {
            'timestamp': self.timestamp.isoformat(),
            'temperature': self.temperature,
            'condition': self.condition,
            'humidity': self.humidity,
            'wind_speed': self.wind_speed
        }

class StatisticsModel(db.Model):
    """Modelo para estadísticas de uso"""
    __tablename__ = 'statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    total_garments = db.Column(db.Integer, default=0)
    total_outfits = db.Column(db.Integer, default=0)
    favorite_color = db.Column(db.String(50), nullable=True)
    favorite_style = db.Column(db.String(50), nullable=True)
    most_used_garment_id = db.Column(db.Integer, db.ForeignKey('garments.id'), nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'total_garments': self.total_garments,
            'total_outfits': self.total_outfits,
            'favorite_color': self.favorite_color,
            'favorite_style': self.favorite_style,
            'last_updated': self.last_updated.isoformat()
        }
