#!/bin/bash
# Script para reiniciar el backend con el modelo entrenado

echo ""
echo "========================================"
echo "Reiniciando Backend PWA Outfit"
echo "========================================"
echo ""

cd "$(dirname "$0")"

# Verificar si el modelo existe
if [ -f garment_classifier_model.h5 ]; then
    echo "[OK] Modelo encontrado: garment_classifier_model.h5"
else
    echo "[ADVERTENCIA] Modelo no encontrado. El classificador usara heuristica"
fi

if [ -f class_labels.npy ]; then
    echo "[OK] Etiquetas encontradas: class_labels.npy"
else
    echo "[ADVERTENCIA] Etiquetas no encontradas"
fi

echo ""
echo "Iniciando Flask backend..."
echo ""

# Ejecutar el backend
./venv/bin/python run.py
