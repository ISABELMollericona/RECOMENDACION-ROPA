"""
Script para probar la clasificación de prendas
"""
import sys
from pathlib import Path

# Agregar rutas
backend_path = str(Path(__file__).parent / "pwa_outfits" / "pwa_backend")
sys.path.insert(0, backend_path)

from ai_models.classifier import GarmentClassifier
from utils.image_processor import ImageProcessor

def test_classification():
    """Prueba la clasificación en imágenes de prueba"""
    classifier = GarmentClassifier()
    
    # Buscar imágenes de prueba
    dataset_path = Path(__file__).parent / "DATASETS" / "fashion-dataset" / "images"
    
    if not dataset_path.exists():
        print(f"Dataset no encontrado en {dataset_path}")
        return
    
    # Obtener algunas imágenes de prueba
    images = list(dataset_path.glob("*.jpg"))[:10]
    
    if not images:
        print("No se encontraron imágenes JPG")
        images = list(dataset_path.glob("*.png"))[:10]
    
    if not images:
        print(f"No hay imágenes en {dataset_path}")
        return
    
    print(f"Probando {len(images)} imágenes...\n")
    
    for img_path in images:
        try:
            # Extraer color
            color_info = ImageProcessor.extract_dominant_color(str(img_path))
            
            # Clasificar
            result = classifier.classify(str(img_path), color_info)
            
            print(f"IMAGE: {img_path.name}")
            print(f"   Tipo: {result.get('garment_type', 'N/A')}")
            print(f"   Color: {result.get('color', 'N/A')}")
            print(f"   Confianza: {result.get('confidence', 0):.2%}")
            print(f"   Estilo: {result.get('style', 'N/A')}")
            print()
        except Exception as e:
            print(f"ERROR en {img_path.name}: {str(e)}\n")

if __name__ == "__main__":
    test_classification()
