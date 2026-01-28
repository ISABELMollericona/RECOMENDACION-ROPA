#!/usr/bin/env python3
"""
Prueba integrada de identificación de colores con el sistema completo
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'pwa_outfits/pwa_backend')

from utils.image_processor import ImageProcessor
from pathlib import Path

print("\n" + "="*70)
print("PRUEBA INTEGRADA: IDENTIFICACIÓN DE COLORES CON IMÁGENES REALES")
print("="*70 + "\n")

# Buscar imágenes en el dataset
dataset_dir = Path('DATASETS/fashion-dataset/images')
if not dataset_dir.exists():
    print(f"✗ ERROR: Directorio no encontrado: {dataset_dir}")
    sys.exit(1)

images = sorted(list(dataset_dir.glob('*.jpg')))
if not images:
    print(f"✗ ERROR: No se encontraron imágenes JPG en {dataset_dir}")
    sys.exit(1)

print(f"Encontradas {len(images)} imágenes de prueba\n")
print("-" * 70)

# Probar con las primeras 10 imágenes
test_images = images[:10]
successful = 0
errors = 0

for img_path in test_images:
    try:
        print(f"\nProcesando: {img_path.name}")
        color_info = ImageProcessor.extract_dominant_color(str(img_path))
        
        dominant = color_info.get('dominant_color', 'unknown')
        rgb = color_info.get('rgb', [0, 0, 0])
        palette = color_info.get('palette', [])
        
        print(f"  Color dominante: {dominant}")
        print(f"  RGB: {tuple(rgb)}")
        print(f"  Paleta: {palette}")
        
        successful += 1
        
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        errors += 1

print("\n" + "-" * 70)
print(f"\nResultados Integrados:")
print(f"  ✓ Procesadas exitosamente: {successful}/{len(test_images)}")
print(f"  ✗ Errores: {errors}/{len(test_images)}")
print("\n" + "="*70)

if successful == len(test_images):
    print("\n✓ TODAS LAS PRUEBAS COMPLETADAS EXITOSAMENTE\n")
    sys.exit(0)
else:
    print(f"\n⚠ {errors} imágenes fallaron\n")
    sys.exit(1)
