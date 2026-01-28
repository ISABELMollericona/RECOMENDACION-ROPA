#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Entry point para ejecutar la aplicación Outfit Recommender PWA
"""

import os
from dotenv import load_dotenv
from app import create_app, db

# Cargar variables de entorno
load_dotenv()

# Crear instancia de la aplicación
app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    """Contexto para flask shell"""
    return {'db': db}

if __name__ == '__main__':
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
        print("✅ Database initialized")

    # Información de inicio
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     👗 Outfit Recommender PWA - Starting Server          ║
    ╠═══════════════════════════════════════════════════════════╣
    """)

    # Ejecutar servidor
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'

    print(f"   🚀 Server: http://localhost:{port}")
    print(f"   📱 API: http://localhost:{port}/api")
    print(f"   🔧 Debug: {debug}")
    print("""    ╚═══════════════════════════════════════════════════════════╝
    """)

    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        use_reloader=debug
    )
