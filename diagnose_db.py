"""
Script para verificar el estado de la BD
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "pwa_outfits" / "pwa_backend"))

from models.database import db, Garment, Outfit
from config import config
from flask import Flask
from datetime import date

app = Flask(__name__)
app.config.from_object(config['development'])

with app.app_context():
    db.init_app(app)
    
    print("=" * 60)
    print("DIAGNOSTICO DE BASE DE DATOS")
    print("=" * 60)
    
    # Prendas
    garments = Garment.query.all()
    print(f"\nTotal de prendas: {len(garments)}")
    if garments:
        print("Detalle:")
        for g in garments:
            print(f"  - {g.id}: {g.garment_type} ({g.color}) - Confianza: {g.ai_confidence:.0%}")
    else:
        print("  [SIN PRENDAS]")
    
    # Outfits
    outfits = Outfit.query.all()
    print(f"\nTotal de outfits: {len(outfits)}")
    if outfits:
        print("Detalle:")
        for o in outfits:
            print(f"  - {o.id}: {o.date} (Score: {o.outfit_score})")
    else:
        print("  [SIN OUTFITS]")
    
    # Outfit de hoy
    today = date.today()
    today_outfit = Outfit.query.filter_by(date=today).first()
    print(f"\nOutfit para hoy ({today}): {'SI' if today_outfit else 'NO'}")
    
    print("\n" + "=" * 60)
