"""
Procesador de imágenes y extractor de características
"""
import cv2
import numpy as np
from PIL import Image
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Procesa y extrae características de imágenes"""
    
    @staticmethod
    def load_image(image_path, size=(224, 224)):
        """
        Carga una imagen y la redimensiona
        
        Args:
            image_path (str): Ruta de la imagen
            size (tuple): Tamaño de salida
            
        Returns:
            np.array: Imagen procesada
        """
        try:
            img = Image.open(image_path)
            img = img.resize(size, Image.Resampling.LANCZOS)
            return np.array(img) / 255.0
        except Exception as e:
            logger.error(f'Error loading image: {str(e)}')
            raise
    
    @staticmethod
    def extract_dominant_color(image_path):
        """
        Extrae el color dominante de una imagen
        
        Args:
            image_path (str): Ruta de la imagen
            
        Returns:
            dict: Color dominante y paleta
        """
        try:
            # Intentar segmentar la prenda para ignorar fondo (p.ej. fondo blanco)
            seg = ImageProcessor.segment_garment(image_path)
            if seg is None:
                img = cv2.imread(str(image_path))
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # type: ignore
            else:
                img = cv2.cvtColor(seg, cv2.COLOR_BGR2RGB)  # type: ignore

            img = cv2.resize(img, (150, 150))

            # Reshape y filtrar píxeles de fondo (casi negros o cero)
            pixel_values = img.reshape((-1, 3)).astype(np.float32)
            non_bg_mask = np.any(pixel_values > 5, axis=1)
            if not np.any(non_bg_mask):
                # no hay pixels útiles, fallback al original completo
                pixel_values = img.reshape((-1, 3)).astype(np.float32)
            else:
                pixel_values = pixel_values[non_bg_mask]

            # K-means clustering sobre píxeles relevantes
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
            K = 3 if len(pixel_values) >= 3 else 1
            _, labels, centers_array = cv2.kmeans(pixel_values, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)  # type: ignore
            centers: list[list[int]] = np.uint8(centers_array).astype(int).tolist()  # type: ignore

            # Obtener color dominante
            dominant_idx = int(np.argmax(np.bincount(labels.flatten())))
            dominant_color = centers[dominant_idx]

            # Convertir RGB a nombre de color
            color_name = ImageProcessor._rgb_to_color_name(dominant_color)

            return {
                'dominant_color': color_name,
                'rgb': dominant_color,
                'palette': [ImageProcessor._rgb_to_color_name(c) for c in centers]
            }
        except Exception as e:
            logger.error(f'Error extracting color: {str(e)}')
            return {
                'dominant_color': 'unknown',
                'rgb': [128, 128, 128],
                'palette': ['unknown']
            }
    
    @staticmethod
    def _rgb_to_color_name(rgb):
        """
        Convierte valores RGB a nombre de color con lógica mejorada
        Utiliza HSV para mejor distinción de colores
        
        Args:
            rgb (list): Valores RGB
            
        Returns:
            str: Nombre del color
        """
        r, g, b = float(rgb[0]), float(rgb[1]), float(rgb[2])
        
        # Normalizar a rango 0-1
        r_norm = r / 255.0
        g_norm = g / 255.0
        b_norm = b / 255.0
        
        # Calcular HSV manualmente
        max_c = max(r_norm, g_norm, b_norm)
        min_c = min(r_norm, g_norm, b_norm)
        delta = max_c - min_c
        
        # Brillo (V)
        v = max_c
        
        # Saturación (S)
        s = delta / max_c if max_c > 0 else 0
        
        # Matiz (H)
        if delta == 0:
            h = 0
        elif max_c == r_norm:
            h = 60 * (((g_norm - b_norm) / delta) % 6)
        elif max_c == g_norm:
            h = 60 * (((b_norm - r_norm) / delta) + 2)
        else:
            h = 60 * (((r_norm - g_norm) / delta) + 4)
        
        if h < 0:
            h += 360
        
        # Escala de grises (muy baja saturación)
        if s < 0.15:  # Muy desaturado
            if v < 0.2:
                return 'negro'
            elif v > 0.85:
                return 'blanco'
            else:
                return 'gris'
        
        # Colores con saturación media/alta
        # Rojo: 0-15° y 330-360° 
        if h < 15 or h >= 330:
            # Marrón: Rojo oscuro-medio con saturación alta
            if v < 0.75 and s > 0.6:
                return 'marrón'
            # Rosa: Rojo claro con baja saturación
            elif v > 0.75 and s < 0.35:
                return 'rosa'
            return 'rojo'
        
        # Naranja: 15-45°
        elif 15 <= h < 45:
            if h < 25 and v < 0.4:
                return 'marrón'  # Naranja oscuro es marrón
            return 'naranja'
        
        # Amarillo: 45-65°
        elif 45 <= h < 65:
            return 'amarillo'
        
        # Verde: 65-170°
        elif 65 <= h < 170:
            return 'verde'
        
        # Cian/Azul claro: 170-200°
        elif 170 <= h < 200:
            if s > 0.4:
                return 'azul'
            return 'gris'
        
        # Azul: 200-260°
        elif 200 <= h < 260:
            return 'azul'
        
        # Púrpura/Magenta: 260-330°
        elif 260 <= h < 330:
            if 315 <= h < 330:
                return 'rosa'
            else:
                return 'púrpura'
        
        # Por defecto
        return 'mixto'
    
    @staticmethod
    def segment_garment(image_path):
        """
        Intenta segmentar la prenda del fondo usando múltiples técnicas
        
        Args:
            image_path (str): Ruta de la imagen
            
        Returns:
            np.array: Imagen segmentada
        """
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                raise ValueError('No se pudo cargar la imagen')
            
            # Convertir a HSV para mejor segmentación
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Crear máscara del fondo blanco/gris claro (fondos típicos)
            lower_white = np.array([0, 0, 180])
            upper_white = np.array([180, 25, 255])
            mask_white = cv2.inRange(hsv, lower_white, upper_white)
            
            # También detectar fondos grises
            lower_gray = np.array([0, 0, 100])
            upper_gray = np.array([180, 15, 180])
            mask_gray = cv2.inRange(hsv, lower_gray, upper_gray)
            
            # Combinar máscaras
            mask = cv2.bitwise_or(mask_white, mask_gray)
            
            # Invertir máscara (queremos la prenda, no el fondo)
            mask = cv2.bitwise_not(mask)
            
            # Aplicar morfología más agresiva
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Aplicar máscara a imagen
            result = cv2.bitwise_and(img, img, mask=mask)
            
            return result
        except Exception as e:
            logger.warning(f'Segmentation failed, returning original: {str(e)}')
            try:
                return cv2.imread(str(image_path))
            except:
                return None
    
    @staticmethod
    def save_image(image_data, save_path):
        """
        Guarda datos de imagen
        
        Args:
            image_data: Datos de imagen (archivo cargado)
            save_path (str): Ruta de guardado
            
        Returns:
            bool: Éxito de la operación
        """
        try:
            Path(save_path).parent.mkdir(parents=True, exist_ok=True)
            image_data.save(save_path)
            return True
        except Exception as e:
            logger.error(f'Error saving image: {str(e)}')
            return False
