r"""
Script para reclasificar prendas existentes en la base de datos.
Ejecutar desde el entorno virtual del proyecto:

venv\Scripts\activate
python pwa_outfits/pwa_backend/scripts/reclassify_garments.py

Este script recorre todas las filas de `Garment`, recalcula el color dominante
usando `ImageProcessor` y el tipo usando `GarmentClassifier`, y actualiza la BD.
"""
import os
import sys
import logging
from pathlib import Path

# Agregar ruta al path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from models.database import db, Garment
from utils.image_processor import ImageProcessor
from ai_models.classifier import GarmentClassifier

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    app = create_app('development')
    classifier = GarmentClassifier()

    with app.app_context():
        garments = Garment.query.all()
        if not garments:
            logger.info('No garments found in database.')
            return

        updated = 0
        for g in garments:
            try:
                path = g.image_path
                if not path or not os.path.exists(path):
                    logger.warning(f'Image not found for garment id={g.id}, path={path}')
                    continue

                color_info = ImageProcessor.extract_dominant_color(path)
                classification = classifier.classify(path, color_info)

                new_type = classification.get('garment_type', g.garment_type)
                new_color = classification.get('color', color_info.get('dominant_color', g.color))
                new_conf = classification.get('confidence', g.ai_confidence or 0.0)

                changed = False
                if new_type != g.garment_type:
                    g.garment_type = new_type
                    changed = True
                if new_color != g.color:
                    g.color = new_color
                    changed = True
                g.ai_confidence = new_conf

                if changed:
                    db.session.add(g)
                    updated += 1
            except Exception as e:
                logger.exception(f'Failed to reclassify garment id={g.id}: {e}')

        db.session.commit()
        logger.info(f'Reclassification finished. Updated {updated} garments out of {len(garments)}.')

if __name__ == '__main__':
    main()
