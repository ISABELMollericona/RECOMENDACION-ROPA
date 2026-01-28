@echo off
REM Script para reiniciar el backend con el modelo entrenado

echo.
echo ========================================
echo Reiniciando Backend PWA Outfit
echo ========================================
echo.

cd /d "%~dp0"

REM Verificar si el modelo existe
if exist garment_classifier_model.h5 (
    echo [OK] Modelo encontrado: garment_classifier_model.h5
) else (
    echo [ADVERTENCIA] Modelo no encontrado. El classificador usara heuristica
)

if exist class_labels.npy (
    echo [OK] Etiquetas encontradas: class_labels.npy
) else (
    echo [ADVERTENCIA] Etiquetas no encontradas
)

echo.
echo Iniciando Flask backend...
echo.

REM Ejecutar el backend
call .\venv\Scripts\python run.py

pause
