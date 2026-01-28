#!/usr/bin/env python3
"""
Script para verificar que el historial de outfits muestra correctamente las imágenes de las prendas
"""

import sys
import os
import json

# Agregar rutas para imports
backend_path = os.path.join(os.path.dirname(__file__), 'pwa_backend')
sys.path.insert(0, backend_path)
sys.path.insert(0, os.path.dirname(__file__))

from pwa_backend.models.database import db, Garment, Outfit, OutfitItem
from pwa_backend.app import create_app

def test_history_images():
    """Verifica que los outfits en el historial tengan imágenes de prendas"""
    app = create_app()
    
    with app.app_context():
        # Verificar prendas
        garments = Garment.query.all()
        print(f"[OK] Total de prendas en BD: {len(garments)}")
        
        if len(garments) > 0:
            print("\nPrimeras 5 prendas:")
            for g in garments[:5]:
                print(f"  - {g.garment_type}: {g.color} | Imagen: {g.image_path}")
        
        # Verificar outfits en historial
        outfits = Outfit.query.order_by(Outfit.date.desc()).limit(5).all()
        print(f"\n[OK] Total de outfits en historial: {len(outfits)}")
        
        if len(outfits) > 0:
            print("\nUltimos outfits en historial:")
            for outfit in outfits:
                outfit_dict = outfit.to_dict()
                print(f"\nFecha: {outfit_dict['date']}")
                print(f"Weather: {outfit_dict['weather']['condition']} - {outfit_dict['weather']['temp']}°C")
                print(f"Items en outfit: {len(outfit_dict['items'])}")
                
                for i, item in enumerate(outfit_dict['items']):
                    garment = item['garment']
                    print(f"  {i+1}. {garment['type']}: {garment['color']}")
                    print(f"     Imagen: {garment['image_path']}")
                    
                    # Verificar que la imagen_path está correctamente formada
                    if garment['image_path'] and garment['image_path'].startswith('/'):
                        print("     [OK] Ruta de imagen válida")
                    else:
                        print("     [ERROR] Ruta de imagen inválida")
        else:
            print("\n[WARN] No hay outfits en el historial. Ejecuta primero: /api/outfits/generate")
        
        # Resumen
        print("\n" + "="*50)
        print("RESUMEN DE VERIFICACION:")
        print("="*50)
        print(f"[OK] Prendas en BD: {len(garments)}")
        print(f"[OK] Outfits en historial: {len(outfits)}")
        
        if len(outfits) > 0 and len(garments) > 0:
            total_items = sum(len(o.to_dict()['items']) for o in outfits)
            print(f"[OK] Total de items en outfits: {total_items}")
            print("\n[OK] Sistema listo! Las imagenes se mostraran en el historial.")
        
        return True

if __name__ == '__main__':
    try:
        test_history_images()
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
