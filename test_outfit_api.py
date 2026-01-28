#!/usr/bin/env python3
"""
Script para probar el endpoint de generación de outfits
"""
import sys
import json
import requests
from pathlib import Path

# Agregar rutas
backend_path = str(Path(__file__).parent / "pwa_outfits" / "pwa_backend")
sys.path.insert(0, backend_path)

# URL de la API
BASE_URL = "http://localhost:5000"

def test_generate_outfit():
    """Prueba la generación de outfit"""
    print("=" * 60)
    print("Prueba de Generación de Outfit")
    print("=" * 60)
    
    # Datos de la petición
    payload = {
        "latitude": -16.5,
        "longitude": -68.15
    }
    
    try:
        print(f"\nPetición POST a: {BASE_URL}/api/outfits/generate")
        print(f"Datos: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{BASE_URL}/api/outfits/generate",
            json=payload,
            timeout=30
        )
        
        print(f"\nEstado: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        data = response.json()
        print(f"\nResponse Body:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        if response.status_code == 200 and data.get('success'):
            print("\n✅ ¡Outfit generado exitosamente!")
            if 'outfit' in data:
                outfit = data['outfit']
                print(f"\nDetalles del outfit:")
                print(f"  - Items: {len(outfit.get('items', []))}")
                print(f"  - Score: {outfit.get('score', 'N/A')}")
                print(f"  - Explicación: {outfit.get('explanation', 'N/A')[:100]}...")
        else:
            print(f"\n❌ Error: {data.get('error', 'Error desconocido')}")
            if 'details' in data:
                print(f"Detalles: {json.dumps(data['details'], indent=2)}")
        
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ Error de conexión: No se puede conectar a {BASE_URL}")
        print(f"Asegúrate de que el servidor está corriendo")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    test_generate_outfit()
