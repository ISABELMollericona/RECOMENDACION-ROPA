#!/usr/bin/env python
"""
Script de prueba para validar el clasificador de prendas
Compara el modelo TensorFlow con el clasificador heurístico
"""
import sys
import logging
from pathlib import Path
import argparse

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar directorio backend al path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from ai_models import GarmentClassifier
from utils.image_processor import ImageProcessor


def test_classifier(image_path):
    """
    Prueba el clasificador en una imagen específica
    
    Args:
        image_path (str): Ruta de la imagen a probar
    """
    image_path = Path(image_path)
    
    if not image_path.exists():
        logger.error(f"Imagen no encontrada: {image_path}")
        return False
    
    logger.info(f"Probando clasificador en: {image_path}")
    
    # Inicializar clasificador
    classifier = GarmentClassifier()
    logger.info(f"Clasificador inicializado - Modelo TF: {classifier.tf_classifier is not None}")
    
    # Extraer color
    color_info = ImageProcessor.extract_dominant_color(str(image_path))
    logger.info(f"Color dominante: {color_info.get('dominant_color', 'desconocido')}")
    
    # Clasificar
    result = classifier.classify(str(image_path), color_info)
    
    if result:
        logger.info("═" * 60)
        logger.info("RESULTADO DE CLASIFICACIÓN")
        logger.info("═" * 60)
        logger.info(f"Tipo de prenda:  {result.get('garment_type', 'N/A')}")
        logger.info(f"Color:           {result.get('color', 'N/A')}")
        logger.info(f"Confianza:       {result.get('confidence', 0):.2%}")
        logger.info(f"Modelo usado:    {result.get('model', 'N/A')}")
        logger.info(f"Estilo:          {result.get('style', 'N/A')}")
        logger.info(f"Estación:        {result.get('season', 'N/A')}")
        logger.info("═" * 60)
        return True
    else:
        logger.error("Error durante la clasificación")
        return False


def test_dataset_samples():
    """
    Prueba el clasificador con muestras del dataset
    """
    dataset_path = Path(__file__).parent.parent.parent / "DATASETS" / "data"
    
    if not dataset_path.exists():
        logger.error(f"Dataset no encontrado en {dataset_path}")
        return False
    
    # Buscar algunas imágenes
    images = list(dataset_path.glob("*.jpg"))[:5]
    
    if not images:
        logger.warning("No se encontraron imágenes JPG")
        return False
    
    classifier = GarmentClassifier()
    
    logger.info(f"Probando con {len(images)} imágenes del dataset")
    logger.info("=" * 60)
    
    results = []
    for img in images:
        logger.info(f"\nImagen: {img.name}")
        color_info = ImageProcessor.extract_dominant_color(str(img))
        result = classifier.classify(str(img), color_info)
        
        if result:
            results.append({
                'imagen': img.name,
                'tipo': result.get('garment_type', 'N/A'),
                'color': result.get('color', 'N/A'),
                'confianza': result.get('confidence', 0),
                'modelo': result.get('model', 'N/A')
            })
            logger.info(f"  → {result.get('garment_type')} ({result.get('confidence'):.2%})")
    
    # Resumen
    logger.info("\n" + "=" * 60)
    logger.info("RESUMEN DE PRUEBAS")
    logger.info("=" * 60)
    for r in results:
        logger.info(f"{r['imagen']:30} → {r['tipo']:15} ({r['confianza']:5.1%}) [{r['modelo']}]")
    
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Prueba el clasificador de prendas')
    parser.add_argument('--image', type=str, help='Ruta de imagen individual a probar')
    parser.add_argument('--dataset', action='store_true', help='Probar con muestras del dataset')
    
    args = parser.parse_args()
    
    if args.image:
        success = test_classifier(args.image)
    elif args.dataset:
        success = test_dataset_samples()
    else:
        parser.print_help()
        success = False
    
    sys.exit(0 if success else 1)
