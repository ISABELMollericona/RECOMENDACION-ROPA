"""
Generador inteligente de outfits usando lógica de combinación
"""
import logging
from datetime import datetime, timedelta
from sqlalchemy import and_, desc
from models.database import db, Garment, Outfit, OutfitItem, WeatherHistory

logger = logging.getLogger(__name__)

class OutfitGenerator:
    """Genera combinaciones inteligentes de outfits"""
    
    # Reglas de combinación por tipo de clima
    WEATHER_RULES = {
        'freezing': {
            'must_have': ['abrigo', 'gorro', 'bufanda'],
            'avoid': ['pantalón corto', 'camiseta sin mangas'],
            'priority_styles': ['formal', 'casual']
        },
        'cold': {
            'must_have': ['suéter', 'abrigo'],
            'avoid': ['pantalón corto'],
            'priority_styles': ['casual', 'formal']
        },
        'mild': {
            'must_have': [],
            'avoid': [],
            'priority_styles': ['casual', 'formal', 'deportivo']
        },
        'hot': {
            'must_have': ['camiseta', 'pantalón corto'],
            'avoid': ['abrigo', 'suéter'],
            'priority_styles': ['casual', 'deportivo']
        },
        'rainy': {
            'must_have': ['impermeable', 'zapatos'],
            'avoid': [],
            'priority_styles': ['casual']
        },
        'snowy': {
            'must_have': ['botas', 'abrigo', 'gorro'],
            'avoid': ['chanclas', 'sandalias'],
            'priority_styles': ['casual']
        }
    }
    
    # Compatibilidad de colores
    COLOR_COMBINATIONS = {
        'negro': ['blanco', 'gris', 'azul', 'rojo', 'amarillo'],
        'blanco': ['negro', 'azul', 'rojo', 'gris'],
        'gris': ['negro', 'blanco', 'azul', 'rojo'],
        'azul': ['blanco', 'negro', 'gris', 'amarillo'],
        'rojo': ['blanco', 'negro', 'gris', 'azul'],
        'verde': ['blanco', 'negro', 'gris'],
        'amarillo': ['azul', 'negro', 'gris'],
    }
    
    @staticmethod
    def generate_outfit(weather_info, location_info=None):
        """
        Genera un outfit basado en clima y disponibilidad de prendas
        
        Args:
            weather_info (dict): Información del clima (con 'type', 'temperature', etc)
            location_info (dict): Información de ubicación
            
        Returns:
            dict: Outfit generado con explicación
        """
        try:
            # Obtener prendas disponibles
            all_garments = Garment.query.all()
            if not all_garments:
                logger.warning('No garments available for outfit generation')
                return {
                    'success': False,
                    'message': 'No garments available',
                    'outfit': None
                }
            
            # Clasificar clima
            weather_type = weather_info.get('type', 'mild')
            rules = OutfitGenerator.WEATHER_RULES.get(weather_type, OutfitGenerator.WEATHER_RULES['mild'])
            
            # Seleccionar prendas
            outfit_items = []
            selected_ids = set()
            explanations = []
            
            logger.debug(f'Generating outfit for weather type: {weather_type}')
            logger.debug(f'Available garments: {len(all_garments)}')
            
            # 1. Prendas obligatorias por clima
            for must_have in rules['must_have']:
                item = OutfitGenerator._find_garment(all_garments, must_have, weather_type)
                if item:
                    outfit_items.append((item, f'Obligatorio por {weather_info.get("condition", "clima")}'))
                    selected_ids.add(item.id)
                    logger.debug(f'Added must-have: {item.garment_type} ({item.color})')
            
            # 2. PRENDAS BASE - CRÍTICO
            # Necesitamos: 1 inferior (pantalón/falda), 1 superior (camisa/suéter), zapatos
            base_categories = {
                'inferior': ['pantalon', 'falda'],
                'superior': ['camisa', 'sueter'],
                'calzado': ['zapatos']
            }
            
            for category, types in base_categories.items():
                added_for_category = False
                for ptype in types:
                    if added_for_category:
                        break
                    
                    # Verificar si ya tenemos este tipo en el outfit
                    already_has = any(g.garment_type.lower() == ptype.lower() for g, _ in outfit_items)
                    
                    if not already_has:
                        # Buscar entre prendas no seleccionadas
                        available = [g for g in all_garments if g.id not in selected_ids and g.garment_type.lower() == ptype.lower()]
                        
                        if available:
                            # Seleccionar la mejor (confianza primero)
                            item = sorted(available, key=lambda g: (-g.ai_confidence, -g.usage_count))[0]
                            role_map = {
                                'inferior': 'Prenda base inferior',
                                'superior': 'Prenda base superior',
                                'calzado': 'Calzado'
                            }
                            outfit_items.append((item, role_map[category]))
                            selected_ids.add(item.id)
                            logger.debug(f'Added {category}: {item.garment_type} ({item.color})')
                            added_for_category = True
                        else:
                            logger.debug(f'No {ptype} available, trying next option...')
                
                if not added_for_category:
                    logger.warning(f'No {category} found')
            
            # 3. Accesorios si es necesario (solo si faltan prendas)
            if len(outfit_items) < 3:
                accessory_types = ['accesorios', 'sombrero', 'bufanda', 'cinturón']
                for acc_type in accessory_types:
                    available = [g for g in all_garments if g.id not in selected_ids and g.garment_type.lower() == acc_type.lower()]
                    if available:
                        item = available[0]
                        outfit_items.append((item, 'Accesorio complementario'))
                        selected_ids.add(item.id)
                        logger.debug(f'Added accessory: {item.garment_type} ({item.color})')
                        if len(outfit_items) >= 3:
                            break
            
            if not outfit_items:
                logger.error('No outfit items could be selected')
                return {
                    'success': False,
                    'message': 'Could not find suitable garments',
                    'outfit': None
                }
            
            # 4. Validar combinación de colores
            outfit_items = OutfitGenerator._validate_color_combination(outfit_items)
            
            # Calcular score
            score = OutfitGenerator._calculate_outfit_score(outfit_items, weather_info)
            
            # Generar explicación
            explanation = OutfitGenerator._generate_explanation(outfit_items, weather_info, score)
            
            logger.info(f'Generated outfit with {len(outfit_items)} items, score: {score}')
            
            return {
                'success': True,
                'items': [{'garment': item[0].to_dict(), 'reason': item[1]} for item in outfit_items],
                'score': score,
                'explanation': explanation,
                'weather': {
                    'condition': weather_info.get('condition', 'Unknown'),
                    'temperature': float(weather_info.get('temperature', 20)),
                    'humidity': float(weather_info.get('humidity', 50)),
                    'wind_speed': float(weather_info.get('wind_speed', 0)),
                    'description': weather_info.get('description', '')
                },
                'location': location_info
            }
            
        except Exception as e:
            logger.error(f'Error generating outfit: {str(e)}', exc_info=True)
            return {
                'success': False,
                'message': str(e),
                'outfit': None
            }
    
    @staticmethod
    def _find_garment(garments, garment_type, weather_type=None):
        """Encuentra una prenda del tipo especificado"""
        candidates = [g for g in garments if g.garment_type.lower() == garment_type.lower()]
        
        if not candidates:
            return None
        
        # Priorizar por estación y uso reciente
        candidates.sort(key=lambda g: (-g.usage_count, g.last_used))
        return candidates[0]
    
    @staticmethod
    def _validate_color_combination(outfit_items):
        """Valida que los colores combinen bien"""
        # Lógica simplificada - en producción se podría mejorar
        if len(outfit_items) < 2:
            return outfit_items
        
        base_color = outfit_items[0][0].color
        valid_items = [outfit_items[0]]
        
        for item, reason in outfit_items[1:]:
            if item.color in OutfitGenerator.COLOR_COMBINATIONS.get(base_color, []):
                valid_items.append((item, reason))
        
        return valid_items
    
    @staticmethod
    def _calculate_outfit_score(outfit_items, weather_info):
        """Calcula un score de 0-100 para el outfit"""
        score = 100
        
        # Penalizar por falta de prendas críticas
        if len(outfit_items) < 3:
            score -= 20
        
        # Bonus por uso reciente
        avg_usage = sum(item[0].usage_count for item in outfit_items) / max(1, len(outfit_items))
        score -= min(10, avg_usage * 2)
        
        return max(0, min(100, score))
    
    @staticmethod
    def _generate_explanation(outfit_items, weather_info, score):
        """Genera una explicación textual del outfit"""
        parts = [
            f"Outfit generado basado en {weather_info.get('condition', 'clima')} "
            f"({weather_info.get('temperature')}°C).",
        ]
        
        if score > 80:
            parts.append("Combinación altamente recomendada.")
        elif score > 60:
            parts.append("Combinación moderada.")
        else:
            parts.append("Opciones limitadas disponibles.")
        
        # Agregar razones específicas
        for item, reason in outfit_items[:3]:
            parts.append(f"• {item.garment_type.capitalize()}: {reason}")
        
        return ' '.join(parts)
    
    @staticmethod
    def check_outfit_history(days=7):
        """Evita repetir outfits recientes"""
        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        recent_outfits = Outfit.query.filter(
            Outfit.date >= cutoff_date
        ).order_by(desc(Outfit.date)).all()
        
        return [o.id for o in recent_outfits]
