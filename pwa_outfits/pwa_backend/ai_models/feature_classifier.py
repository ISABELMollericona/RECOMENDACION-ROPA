"""
Modelo mejorado de clasificación de prendas basado en características visuales
Sin dependencias de TensorFlow (evita problemas de instalación)
"""
import logging
import cv2
import numpy as np
from pathlib import Path
from collections import defaultdict
import pickle

logger = logging.getLogger(__name__)

class FeatureBasedGarmentClassifier:
    """
    Clasificador de prendas basado en análisis de características visuales:
    - Color dominante
    - Aspecto ratio (altura/ancho)
    - Textura (varianza de gradientes)
    - Distribución de píxeles
    """
    
    # Mappeos de característica a tipo de prenda
    GARMENT_RULES = {
        'pantalón': {
            'colors': ['azul', 'negro', 'gris', 'rojo', 'verde', 'marrón', 'blanco'],
            'aspect_range': (0.8, 2.5),  # Shorts: más pequeños, aspect bajo
            'centroid_y_min': 0.40,  # Empieza en mid-body (shorts)
            'centroid_y_max': 0.70,  # Termina arriba (no toca pies)
            'texture_importance': 'medium'
        },
        'falda': {
            'colors': ['negro', 'gris', 'rojo', 'blanco', 'azul', 'marrón', 'verde'],
            'aspect_range': (1.2, 4.5),  # Faldas: más largas
            'centroid_y_min': 0.50,  # Empieza más abajo que shorts
            'centroid_y_max': 0.85,  # Baja más (cubre piernas)
            'texture_importance': 'low'
        },
        'vestido': {
            'colors': ['negro', 'rojo', 'blanco', 'azul', 'rosa', 'púrpura', 'verde'],
            'aspect_range': (1.8, 5.5),  # Muy vertical (cuerpo completo)
            'centroid_y_min': 0.35,  # Empieza alto (pecho)
            'centroid_y_max': 0.90,  # Baja mucho (tobillos)
            'texture_importance': 'low'
        },
        'camisa': {
            'colors': ['blanco', 'azul', 'negro', 'gris', 'rojo', 'verde'],
            'aspect_range': (0.7, 1.5),  # Corta y ancha (solo torso)
            'centroid_y_min': 0.20,  # Muy arriba (pecho)
            'centroid_y_max': 0.38,  # Termina antes del cinturón
            'texture_importance': 'high'
        },
        'suéter': {
            'colors': ['negro', 'blanco', 'gris', 'rojo', 'azul', 'marrón', 'verde'],
            'aspect_range': (0.75, 1.6),  # Similar a camisa
            'centroid_y_min': 0.18,
            'centroid_y_max': 0.42,
            'texture_importance': 'high'
        },
        'abrigo': {
            'colors': ['negro', 'gris', 'marrón', 'blanco', 'azul'],
            'aspect_range': (1.1, 3.0),  # Más largo que camisa
            'centroid_y_min': 0.25,
            'centroid_y_max': 0.65,
            'texture_importance': 'medium'
        },
        'zapatos': {
            'colors': ['negro', 'gris', 'marrón', 'blanco', 'azul', 'rojo'],
            'aspect_range': (0.2, 0.7),  # Muy pequeños y anchos
            'centroid_y_min': 0.0,
            'centroid_y_max': 1.0,
            'texture_importance': 'low'
        },
        'accesorios': {
            'colors': ['negro', 'gris', 'blanco', 'marrón', 'dorado'],
            'aspect_range': (0.1, 1.2),  # Muy pequeños
            'centroid_y_min': 0.0,
            'centroid_y_max': 1.0,
            'texture_importance': 'low'
        }
    }
    
    def __init__(self):
        """Inicializa el clasificador"""
        self.model_path = None
        self.is_loaded = True
    
    def classify(self, image_path, color_info=None):
        """
        Clasifica una prenda analizando múltiples características visuales
        
        Args:
            image_path (str): Ruta de la imagen
            color_info (dict): Información de color extraída previamente
            
        Returns:
            dict: Clasificación con confidence scores
        """
        try:
            # Extraer características
            features = self._extract_features(image_path, color_info)
            
            if features is None:
                return {
                    'garment_type': 'desconocido',
                    'color': 'desconocido',
                    'style': 'casual',
                    'season': 'all-season',
                    'confidence': 0.0
                }
            
            # Clasificar basado en características
            garment_type, confidence = self._classify_by_features(features)
            
            color = features.get('color', 'desconocido')
            
            return {
                'garment_type': garment_type,
                'color': color,
                'style': self._classify_style(image_path),
                'season': self._classify_season(image_path),
                'confidence': confidence
            }
            
        except Exception as e:
            logger.error(f'Error classifying garment: {str(e)}')
            return {
                'garment_type': 'desconocido',
                'color': 'desconocido',
                'style': 'casual',
                'season': 'all-season',
                'confidence': 0.0
            }
    
    def _extract_features(self, image_path, color_info=None):
        """Extrae características visuales de la imagen"""
        try:
            # Segmentación
            seg = self._segment_garment(image_path)
            if seg is None:
                seg = cv2.imread(str(image_path))
                if seg is None:
                    return None
            
            # Convertir a escala de grises
            if len(seg.shape) == 3:
                gray = cv2.cvtColor(seg, cv2.COLOR_BGR2GRAY)
            else:
                gray = seg
            
            # Mask de píxeles relevantes - MÁS TOLERANTE
            mask = (gray > 15) & (gray < 245)
            coords = np.column_stack(np.where(mask))
            
            if coords.size == 0:
                return None
            
            ys = coords[:, 0]
            xs = coords[:, 1]
            h = ys.max() - ys.min() + 1
            w = xs.max() - xs.min() + 1
            aspect = h / (w + 1e-6)
            
            # Centroid normalizado (importante para altura)
            img_h = seg.shape[0]
            centroid_y = ys.mean() / img_h if img_h > 0 else 0.5
            
            # Color dominante
            if color_info:
                color = color_info.get('dominant_color', 'desconocido')
            else:
                from utils.image_processor import ImageProcessor
                color_info = ImageProcessor.extract_dominant_color(image_path)
                color = color_info.get('dominant_color', 'desconocido')
            
            # Textura
            texture = self._calculate_texture(gray, mask)
            
            # Distribución vertical (importante para distinguir)
            upper_third = np.count_nonzero(mask[:img_h//3])
            middle_third = np.count_nonzero(mask[img_h//3:2*img_h//3])
            lower_third = np.count_nonzero(mask[2*img_h//3:])
            
            total_pixels = np.count_nonzero(mask)
            
            features = {
                'aspect_ratio': aspect,
                'centroid_y': centroid_y,
                'color': color,
                'texture': texture,
                'area': total_pixels,
                'upper_ratio': upper_third / (total_pixels + 1),
                'middle_ratio': middle_third / (total_pixels + 1),
                'lower_ratio': lower_third / (total_pixels + 1),
            }
            
            logger.debug(f"Features - aspect: {aspect:.2f}, centroid_y: {centroid_y:.2f}, color: {color}, texture: {texture:.2f}")
            
            return features
        except Exception as e:
            logger.debug(f'Feature extraction failed: {str(e)}')
            return None
    
    def _segment_garment(self, image_path):
        """Intenta segmentar la prenda del fondo"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return None
            
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Detectar fondos claros (blanco, gris claro)
            lower_white = np.array([0, 0, 180])
            upper_white = np.array([180, 30, 255])
            mask = cv2.inRange(hsv, lower_white, upper_white)
            mask = cv2.bitwise_not(mask)
            
            # Aplicar morfología más fuerte para limpiar
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Aplicar mask
            result = cv2.bitwise_and(img, img, mask=mask)
            return result
        except Exception as e:
            logger.debug(f'Segmentation failed: {str(e)}')
            return None
    
    def _calculate_texture(self, gray, mask):
        """Calcula medida de textura"""
        try:
            if mask is None or not np.any(mask):
                return 0.0
            
            masked_gray = gray.copy()
            masked_gray[~mask] = 0
            
            grad_x = cv2.Sobel(masked_gray, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(masked_gray, cv2.CV_64F, 0, 1, ksize=3)
            
            texture = np.mean(np.abs(grad_x[mask]) + np.abs(grad_y[mask]))
            return float(texture)
        except Exception:
            return 0.0
    
    def _classify_by_features(self, features):
        """Clasifica basado en características extraídas"""
        aspect = features['aspect_ratio']
        centroid_y = features['centroid_y']
        color = features['color']
        texture = features['texture']
        lower_ratio = features['lower_ratio']
        
        scores = {}
        
        # Evaluar cada tipo de prenda
        for garment_type, rules in self.GARMENT_RULES.items():
            score = 0.0
            
            # PESO 1: Aspecto ratio (muy importante para distinguir)
            if rules['aspect_range'][0] <= aspect <= rules['aspect_range'][1]:
                score += 40  # Aumentado porque es CRÍTICO
            else:
                # Penalidad proporcional a la distancia
                min_dist = min(abs(aspect - rules['aspect_range'][0]), 
                              abs(aspect - rules['aspect_range'][1]))
                score -= min(30, min_dist * 15)  # Penalidad más fuerte
            
            # PESO 2: Rango centroid_y (CRÍTICO para shorts vs camisas)
            centroid_max = rules.get('centroid_y_max', 1.0)
            centroid_min = rules.get('centroid_y_min', 0.0)
            
            if centroid_min <= centroid_y <= centroid_max:
                score += 35  # Aumentado
            else:
                # Penalidad MUY fuerte si está fuera de rango
                if centroid_y < centroid_min:
                    dist = centroid_min - centroid_y
                else:
                    dist = centroid_y - centroid_max
                score -= min(40, dist * 60)  # Penalidad FUERTE
            
            # PESO 3: Color
            if color in rules['colors']:
                score += 15
            else:
                score -= 5
            
            # PESO 4: Textura
            texture_bonus = 0
            if rules['texture_importance'] == 'high' and texture > 5:
                texture_bonus = 10
            elif rules['texture_importance'] == 'medium' and 3 < texture <= 10:
                texture_bonus = 6
            elif rules['texture_importance'] == 'low':
                texture_bonus = 2 if texture < 5 else 1
            score += texture_bonus
            
            scores[garment_type] = max(0.0, score)
        
        # Clasificación
        if not scores or all(s == 0 for s in scores.values()):
            return 'desconocido', 0.0
        
        best_type = max(scores.items(), key=lambda x: x[1])[0]
        max_score = scores[best_type]
        confidence = min(0.99, max(0.1, max_score / 100.0))
        
        logger.debug(f"Scores: {scores}, Best: {best_type} ({confidence:.2f})")
        
        return best_type, confidence
    
    def _classify_style(self, image_path):
        """Clasifica el estilo"""
        path_name = Path(image_path).name.lower()
        
        if any(w in path_name for w in ['sport', 'athletic', 'gym']):
            return 'deportivo'
        elif any(w in path_name for w in ['formal', 'suit', 'dress']):
            return 'formal'
        elif any(w in path_name for w in ['bohemian', 'bohemio']):
            return 'bohemio'
        
        return 'casual'
    
    def _classify_season(self, image_path):
        """Clasifica la estación"""
        path_name = Path(image_path).name.lower()
        
        if any(w in path_name for w in ['summer', 'verano']):
            return 'verano'
        elif any(w in path_name for w in ['winter', 'invierno']):
            return 'invierno'
        elif any(w in path_name for w in ['spring', 'primavera']):
            return 'primavera'
        elif any(w in path_name for w in ['fall', 'autumn', 'otoño']):
            return 'otoño'
        
        return 'all-season'
