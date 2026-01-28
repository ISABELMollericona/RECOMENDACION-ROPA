#!/usr/bin/env python3
"""
Script de prueba para validar la mejora en identificación de colores
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'pwa_outfits/pwa_backend')

from utils.image_processor import ImageProcessor
import numpy as np

# Pruebas de valores RGB a nombre de color
test_cases = [
    # (RGB, Nombre esperado)
    ([255, 0, 0], 'rojo'),           # Rojo puro
    ([0, 255, 0], 'verde'),          # Verde puro
    ([0, 0, 255], 'azul'),           # Azul puro
    ([255, 255, 0], 'amarillo'),     # Amarillo
    ([255, 128, 0], 'naranja'),      # Naranja
    ([128, 0, 128], 'púrpura'),      # Púrpura
    ([255, 192, 203], 'rosa'),       # Rosa
    ([165, 42, 42], 'marrón'),       # Marrón
    ([0, 0, 0], 'negro'),            # Negro puro
    ([255, 255, 255], 'blanco'),     # Blanco puro
    ([128, 128, 128], 'gris'),       # Gris medio
    ([100, 100, 100], 'gris'),       # Gris oscuro
    ([200, 200, 200], 'gris'),       # Gris claro
    # Pruebas con valores cercanos
    ([240, 20, 10], 'rojo'),         # Rojo oscuro/marrón
    ([20, 180, 20], 'verde'),        # Verde puro
    ([30, 30, 200], 'azul'),         # Azul puro
    ([255, 200, 50], 'naranja'),     # Naranja claro
    ([180, 100, 200], 'púrpura'),    # Púrpura claro
]

print("=" * 60)
print("TEST DE IDENTIFICACIÓN DE COLORES")
print("=" * 60)

passed = 0
failed = 0

for rgb, expected in test_cases:
    result = ImageProcessor._rgb_to_color_name(rgb)
    status = "✓ PASS" if result == expected else "✗ FAIL"
    if result == expected:
        passed += 1
    else:
        failed += 1
    
    print(f"{status}: RGB{tuple(rgb)} -> {result:15} (esperado: {expected})")

print("=" * 60)
print(f"Resultados: {passed} pasadas, {failed} fallidas")
print("=" * 60)

# Prueba con imagen real si existe
print("\nPruebas con imagen real (si existen)...")
import os
from pathlib import Path

# Buscar imágenes en el dataset
dataset_dir = Path('DATASETS/fashion-dataset/images')
if dataset_dir.exists():
    images = list(dataset_dir.glob('*.jpg'))[:5]  # Primeras 5 imágenes
    if images:
        print(f"Encontradas {len(images)} imágenes de prueba")
        for img_path in images:
            try:
                color_info = ImageProcessor.extract_dominant_color(str(img_path))
                print(f"  {img_path.name}: {color_info['dominant_color']} RGB{tuple(color_info['rgb'])}")
            except Exception as e:
                print(f"  {img_path.name}: Error - {e}")
    else:
        print("No se encontraron imágenes JPG en dataset")
else:
    print(f"Directorio de dataset no encontrado: {dataset_dir}")

print("\n✓ Pruebas de identificación de colores completadas")
