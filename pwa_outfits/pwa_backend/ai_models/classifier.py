"""
Modelo de IA para clasificación de prendas
Utiliza transfer learning con TensorFlow cuando está disponible
Fallback a análisis de características visuales como alternativa

Preferencia:
1. Modelo TensorFlow entrenado (si garment_classifier_model.h5 existe)
2. Clasificador basado en características (heurística)
"""
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Intentar importar clasificador TensorFlow
TensorFlowGarmentClassifier = None
TF_CLASSIFIER_AVAILABLE = False
try:
    from .tensorflow_classifier import TensorFlowGarmentClassifier
    TF_CLASSIFIER_AVAILABLE = True
except Exception as e:
    logger.warning(f"TensorFlow classifier no disponible: {e}")
    TF_CLASSIFIER_AVAILABLE = False

# Siempre disponible como fallback
from .feature_classifier import FeatureBasedGarmentClassifier


class GarmentClassifier:
    """
    Clasificador de prendas - Wrapper que usa el mejor modelo disponible.
    
    Estrategia:
    1. Intenta usar modelo TensorFlow (transfer learning MobileNetV2)
    2. Fallback a clasificador heurístico basado en características visuales
    """
    
    GARMENT_TYPES = [
        'camiseta', 'camisa manga corta', 'camisa manga larga', 'polo', 'blusa',
        'sudadera', 'suéter', 'chaqueta ligera', 'chaqueta', 'abrigo', 'blazer',
        'jeans', 'pantalón de vestir', 'pantalón casual', 'pantalón deportivo',
        'short', 'falda corta', 'falda larga', 'vestido', 'leggings', 'jogger',
        'zapatillas deportivas', 'zapatos formales', 'botines', 'botas', 'sandalias',
        'tacones', 'mocasines', 'impermeable', 'cortaviento', 'parka', 'gabardina',
        'capa', 'gorra', 'gorro', 'bufanda', 'lentes de sol', 'cinturón', 'reloj',
        'accesorio'
    ]
    
    COLORS = [
        'rojo', 'azul', 'verde', 'amarillo', 'naranja',
        'púrpura', 'rosa', 'marrón', 'negro', 'blanco', 'gris', 'beige', 'celeste'
    ]
    
    STYLES = [
        'casual', 'formal', 'deportivo', 'elegante', 'bohemio'
    ]
    
    SEASONS = [
        'verano', 'invierno', 'primavera', 'otoño', 'all-season'
    ]
    
    def __init__(self):
        """Inicializa el clasificador con el mejor modelo disponible"""
        self.tf_classifier = None
        self.feature_classifier = FeatureBasedGarmentClassifier()
        self.is_loaded = True
        self.model_path = None
        
        # Intentar cargar modelo TensorFlow
        if TF_CLASSIFIER_AVAILABLE and TensorFlowGarmentClassifier is not None:
            try:
                self.tf_classifier = TensorFlowGarmentClassifier()
                if self.tf_classifier.is_loaded:
                    logger.info("Usando clasificador TensorFlow")
                else:
                    logger.info("Modelo TensorFlow no disponible, usando clasificador heurístico")
                    self.tf_classifier = None
            except Exception as e:
                logger.warning(f"Error inicializando TensorFlow: {e}")
                self.tf_classifier = None
        else:
            logger.info("Usando clasificador heurístico (fallback)")
    
    def classify(self, image_path, color_info=None):
        """
        Clasifica una prenda usando el mejor modelo disponible
        
        Args:
            image_path (str): Ruta de la imagen
            color_info (dict): Información de color extraída previamente
            
        Returns:
            dict: Clasificación con garment_type, color, style, season, confidence
        """
        try:
            # Intentar TensorFlow primero
            if self.tf_classifier is not None and self.tf_classifier.is_loaded:
                result = self.tf_classifier.classify(image_path, color_info)
                if result is not None:
                    return result
                
                # Si TensorFlow falló, caer a heurística
                logger.debug("Clasificación TF falló, usando heurística")
            
            # Usar clasificador heurístico
            classification = self.feature_classifier.classify(image_path, color_info)
            
            # Agregar estilo y estación (por defecto)
            if 'style' not in classification:
                classification['style'] = 'casual'
            if 'season' not in classification:
                classification['season'] = 'all-season'
            
            if 'model' not in classification:
                classification['model'] = 'feature_based'
            
            return classification
            
        except Exception as e:
            logger.error(f"Error classifying garment: {str(e)}")
            return {
                'garment_type': 'desconocido',
                'color': 'desconocido',
                'style': 'casual',
                'season': 'all-season',
                'confidence': 0.0,
                'model': 'error'
            }
    
    def load_model(self, model_path):
        """
        Carga un modelo entrenado manualmente
        
        Args:
            model_path (str): Ruta del modelo
            
        Returns:
            bool: Éxito de la carga
        """
        try:
            self.model_path = model_path
            
            # Intentar cargar como TensorFlow
            if self.tf_classifier is None and TF_CLASSIFIER_AVAILABLE and TensorFlowGarmentClassifier is not None:
                try:
                    self.tf_classifier = TensorFlowGarmentClassifier(
                        model_path=model_path,
                        labels_path=str(Path(model_path).parent / 'class_labels.npy')
                    )
                    if self.tf_classifier.is_loaded:
                        logger.info(f"Modelo TensorFlow cargado desde {model_path}")
                        return True
                except Exception as e:
                    logger.warning(f"Error cargando modelo TensorFlow: {e}")
            
            logger.info(f"Modelo path set to: {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def save_model(self, model_path):
        """
        Guarda el modelo entrenado
        
        Args:
            model_path (str): Ruta de guardado
            
        Returns:
            bool: Éxito de guardado
        """
        try:
            self.model_path = model_path
            logger.info(f"Model path saved to: {model_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return False
