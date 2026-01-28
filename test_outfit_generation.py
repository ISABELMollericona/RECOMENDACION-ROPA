"""
Script para probar la generación de outfits
"""
import sys
from pathlib import Path

# Agregar rutas
backend_path = str(Path(__file__).parent / "pwa_outfits" / "pwa_backend")
sys.path.insert(0, backend_path)

from models.database import db, Garment
from utils.outfit_generator import OutfitGenerator
from config import config
from flask import Flask

# Crear app
app = Flask(__name__)
app.config.from_object(config['development'])

# Inicializar DB
with app.app_context():
    db.init_app(app)
    
    # Obtener prendas
    garments = Garment.query.all()
    print(f"Total de prendas disponibles: {len(garments)}\n")
    
    if len(garments) >= 3:
        print("Listando prendas:")
        for g in garments[:10]:
            print(f"  - {g.garment_type.capitalize()}: {g.color} (confianza: {g.ai_confidence:.1%})")
        print()
        
        # Generar outfit
        print("Generando outfit...")
        weather_info = {
            'type': 'mild',
            'temperature': 22,
            'condition': 'Partly Cloudy',
            'humidity': 65,
        }
        
        outfit = OutfitGenerator.generate_outfit(weather_info)
        
        if outfit.get('success'):
            print(f"[OK] Outfit generado exitosamente!")
            print(f"  Score: {outfit.get('score')}/100")
            print(f"  Items: {len(outfit.get('items', []))}")
            for item in outfit.get('items', []):
                g = item.get('garment', {})
                print(f"    - {g.get('type', 'N/A').capitalize()}: {g.get('color')} ({item.get('reason')})")
            print(f"\n  Explicacion: {outfit.get('explanation', 'N/A')}")
        else:
            print(f"[ERROR] {outfit.get('message')}")
    else:
        print(f"No hay suficientes prendas (necesita 3+, tiene {len(garments)})")
        print("\nPrendas actuales:")
        for g in garments:
            print(f"  - {g.garment_type}: {g.color}")
        print("\nNecesitas agregar: pantalones, faldas, etc.")
