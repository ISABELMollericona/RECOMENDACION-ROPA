"""
Clasificador basado en modelo TensorFlow entrenado
Usa transfer learning con MobileNetV2 en dataset de moda
"""
import logging
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

try:
    import tensorflow as tf
    from tensorflow import keras  # type: ignore
    TF_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    TF_AVAILABLE = False
    keras = None  # type: ignore
    logger.warning("TensorFlow no disponible, usando fallback a clasificador heurístico")


class TensorFlowGarmentClassifier:
    """
    Clasificador de prendas usando modelo CNN entrenado con TensorFlow
    
    Carga el modelo guardado en 'garment_classifier_model.h5' y usa
    las clases etiquetadas en 'class_labels.npy'
    """
    
    def __init__(self, model_path='garment_classifier_model.h5', labels_path='class_labels.npy'):
        """
        Inicializa el clasificador TensorFlow
        
        Args:
            model_path (str): Ruta del modelo .h5
            labels_path (str): Ruta del archivo de etiquetas .npy
        """
        self.model = None
        self.class_names = None
        self.model_path = model_path
        self.labels_path = labels_path
        self.is_loaded = False
        
        # Intentar cargar el modelo
        self.load_model()
    
    def load_model(self) -> bool:
        """Carga el modelo TensorFlow si existe"""
        if not TF_AVAILABLE or keras is None:
            logger.warning("TensorFlow no disponible")
            return False
        
        model_file = Path(self.model_path)
        labels_file = Path(self.labels_path)
        
        if not model_file.exists() or not labels_file.exists():
            logger.debug(f"Modelo o etiquetas no encontrados en {model_file} o {labels_file}")
            return False
        
        try:
            # Cargar modelo y etiquetas
            self.model = keras.models.load_model(str(model_file))
            self.class_names = np.load(str(labels_file), allow_pickle=True)
            self.is_loaded = True
            
            logger.info(f"Modelo TensorFlow cargado exitosamente")
            logger.info(f"Clases: {self.class_names}")
            return True
            
        except Exception as e:
            logger.error(f"Error cargando modelo TensorFlow: {str(e)}")
            self.is_loaded = False
            return False
    
    def classify(self, image_path: str, color_info: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Clasifica una prenda usando el modelo entrenado
        
        Args:
            image_path (str): Ruta de la imagen
            color_info (dict): Información de color (no usado por este modelo)
            
        Returns:
            dict: Clasificación con garment_type, confidence, etc.
        """
        if not self.is_loaded or self.model is None or keras is None:
            return None
        
        try:
            # Cargar y preprocesar imagen
            image = keras.preprocessing.image.load_img(image_path, target_size=(224, 224))
            image_array = keras.preprocessing.image.img_to_array(image)
            image_array = np.expand_dims(image_array, axis=0)
            image_array = image_array / 255.0  # Normalizar
            
            # Predecir
            predictions = self.model.predict(image_array, verbose=0)  # type: ignore
            if predictions is None or len(predictions) == 0:
                return None
            
            predicted_class_idx = np.argmax(predictions[0])  # type: ignore
            confidence = float(predictions[0][predicted_class_idx])  # type: ignore
            predicted_class = str(self.class_names[predicted_class_idx])  # type: ignore
            
            result = {
                'garment_type': predicted_class,
                'confidence': confidence,
                'color': color_info.get('dominant_color', 'desconocido') if color_info else 'desconocido',
                'style': 'casual',
                'season': 'all-season',
                'model': 'tensorflow'
            }
            
            logger.debug(f"TF Clasificación: {predicted_class} (conf: {confidence:.3f})")
            return result
            
        except Exception as e:
            logger.error(f"Error en clasificación TF: {str(e)}")
            return None
