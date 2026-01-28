"""Modelos de base de datos para PWA Outfit Recommender"""
from .database import db, Garment, Outfit, OutfitItem, WeatherHistory, StatisticsModel

__all__ = ['db', 'Garment', 'Outfit', 'OutfitItem', 'WeatherHistory', 'StatisticsModel']
