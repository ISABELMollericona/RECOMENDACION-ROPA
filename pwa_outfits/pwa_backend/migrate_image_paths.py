#!/usr/bin/env python3
"""
Script para migrar las rutas de imágenes de absoluto a relativo
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from models.database import db, Garment
from app import create_app

def migrate_image_paths():
    """Convierte rutas absolutas de imágenes a rutas relativas"""
    app = create_app()
    
    with app.app_context():
        garments = Garment.query.all()
        updated = 0
        
        print(f"Migrando {len(garments)} prendas...")
        
        for garment in garments:
            if garment.image_path and not garment.image_path.startswith('/'):
                # Extraer el nombre del archivo desde la ruta absoluta
                filename = os.path.basename(garment.image_path)
                new_path = f"/uploads/{filename}"
                
                print(f"  {garment.id}: {garment.image_path[:50]}...")
                print(f"           -> {new_path}")
                
                garment.image_path = new_path
                db.session.add(garment)
                updated += 1
        
        if updated > 0:
            db.session.commit()
            print(f"\n[OK] {updated} prendas migradas exitosamente!")
        else:
            print("\n[OK] No hay prendas para migrar")
        
        return True

if __name__ == '__main__':
    try:
        migrate_image_paths()
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
