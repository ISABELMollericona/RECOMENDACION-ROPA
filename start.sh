#!/bin/bash

# Script para iniciar la aplicación Flask PWA (Linux/Mac)

echo ""
echo "===================================="
echo " Outfit Recommender - Flask PWA"
echo "===================================="
echo ""

# Verificar si está en la carpeta correcta
if [ ! -f "backend/app.py" ]; then
    echo "Error: Asegúrate de ejecutar este script desde la raíz del proyecto"
    exit 1
fi

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo "Error: No se pudo activar el entorno virtual"
    echo "Por favor, crea el entorno virtual primero:"
    echo "  python -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r backend/requirements.txt"
    exit 1
fi

# Ir a la carpeta backend
cd backend

# Establecer variables de entorno
export FLASK_APP=app.py
export FLASK_ENV=development
export FLASK_DEBUG=1

echo ""
echo "Iniciando servidor Flask..."
echo "La aplicación estará disponible en: http://localhost:5000"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo ""

# Ejecutar la aplicación
python run.py
