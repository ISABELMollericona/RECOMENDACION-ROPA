"""
Script para agregar prendas de prueba a la base de datos
"""
import sys
from pathlib import Path
import os
from shutil import copy2

# Agregar rutas
sys.path.insert(0, str(Path(__file__).parent / "pwa_outfits" / "pwa_backend"))

from pwa_outfits.pwa_backend.models.database import db, Garment
from pwa_outfits.pwa_backend.config import config
from flask import Flask

# Crear app
app = Flask(__name__)
app.config.from_object(config['development'])

# Inicializar DB
with app.app_context():
    db.init_app(app)
    
    # Prendas de prueba (basadas en clasificaciones correctas)
    test_garments = [
        {
            'type': 'pantalon',
            'color': 'azul',
            'style': 'casual',
            'season': 'all-season',
            'confidence': 0.92,
        },
        {
            'type': 'falda',
            'color': 'rojo',
            'style': 'casual',
            'season': 'all-season',
            'confidence': 0.91,
        },
        {
            'type': 'sueter',
            'color': 'negro',
            'style': 'casual',
            'season': 'all-season',
            'confidence': 0.99,
        },
        {
            'type': 'camisa',
            'color': 'negro',
            'style': 'casual',
            'season': 'all-season',
            'confidence': 0.99,
        },
        {
            'type': 'zapatos',
            'color': 'negro',
            'style': 'casual',
            'season': 'all-season',
            'confidence': 0.95,
        },
        {
            'type': 'pantalon',
            'color': 'negro',
            'style': 'formal',
            'season': 'all-season',
            'confidence': 0.90,
        },
        {
            'type': 'falda',
            'color': 'negro',
            'style': 'formal',
            'season': 'all-season',
            'confidence': 0.92,
        },
        {
            'type': 'camisa',
            'color': 'blanco',
            'style': 'formal',
            'season': 'all-season',
            'confidence': 0.95,
        },
    ]
    
    # Obtener una imagen de ejemplo
    example_image = Path(__file__).parent / "pwa_outfits" / "pwa_backend" / "uploads" / "example.jpg"
    if not example_image.exists():
        print(f"Creando directorio: {example_image.parent}")
        example_image.parent.mkdir(parents=True, exist_ok=True)
        # Crear una imagen dummy si no existe
        from PIL import Image
        img = Image.new('RGB', (224, 224), color='white')
        img.save(example_image)
        print(f"Imagen de ejemplo creada: {example_image}")
    
    # Agregar prendas
    added = 0
    for i, garment_data in enumerate(test_garments):
        # Crear copia de la imagen
        filename = f"test_garment_{i}.jpg"
        image_path = example_image.parent / filename
        
        # Si no existe, crear copia
        if not image_path.exists():
            copy2(example_image, image_path)
        
        # Crear prenda
        garment = Garment()
        garment.filename = filename
        garment.image_path = str(image_path)
        garment.garment_type = garment_data['type']
        garment.color = garment_data['color']
        garment.style = garment_data['style']
        garment.season = garment_data['season']
        garment.ai_confidence = garment_data['confidence']
        
        db.session.add(garment)
        added += 1
        print(f"Agregando: {garment_data['type'].capitalize()} {garment_data['color']}")
    
    db.session.commit()
    
    # Ver total
    total = Garment.query.count()
    print(f"\nTotal de prendas en BD: {total}")
    print("Prendas agregadas: {}".format(added))
    
    # Listar todas
    print("\nInventario actual:")
    for g in Garment.query.all():
        print(f"  - {g.garment_type.capitalize()}: {g.color} (confianza: {g.ai_confidence:.1%})")
