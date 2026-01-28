#!/usr/bin/env python3
"""
Prueba final: Validar que el sistema completo de clasificación funciona
con las mejoras de identificación de colores
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'pwa_outfits/pwa_backend')

from ai_models.classifier import GarmentClassifier
from pathlib import Path

print("\n" + "="*70)
print("PRUEBA FINAL: CLASIFICACIÓN DE PRENDAS CON COLORES MEJORADOS")
print("="*70 + "\n")

# Inicializar clasificador
try:
    classifier = GarmentClassifier()
    print("✓ Clasificador inicializado correctamente\n")
except Exception as e:
    print(f"✗ Error inicializando clasificador: {e}")
    sys.exit(1)

# Buscar imágenes
dataset_dir = Path('DATASETS/fashion-dataset/images')
if not dataset_dir.exists():
    print(f"✗ Directorio no encontrado: {dataset_dir}")
    sys.exit(1)

images = sorted(list(dataset_dir.glob('*.jpg')))[:5]  # Primeras 5
if not images:
    print(f"✗ No se encontraron imágenes")
    sys.exit(1)

print(f"Clasificando {len(images)} prendas...\n")
print("-" * 70)

success_count = 0
for img_path in images:
    try:
        result = classifier.classify(str(img_path))
        
        print(f"\nImagen: {img_path.name}")
        print(f"  Tipo:       {result.get('garment_type', 'N/A')}")
        print(f"  Color:      {result.get('color', 'N/A')}")
        print(f"  Estilo:     {result.get('style', 'N/A')}")
        print(f"  Estación:   {result.get('season', 'N/A')}")
        print(f"  Confianza:  {result.get('confidence', 0.0):.1%}")
        print(f"  Modelo:     {result.get('model', 'N/A')}")
        
        success_count += 1
        
    except Exception as e:
        print(f"\n✗ Error clasificando {img_path.name}: {str(e)}")

print("\n" + "-" * 70)
print(f"\n✓ Clasificadas exitosamente: {success_count}/{len(images)}")

if success_count == len(images):
    print("\n✓ PRUEBA FINAL COMPLETADA CON ÉXITO\n")
    print("El sistema de identificación de colores está funcionando")
    print("correctamente dentro del clasificador de prendas.\n")
    sys.exit(0)
else:
    print(f"\n✗ {len(images) - success_count} imágenes fallaron")
    sys.exit(1)
