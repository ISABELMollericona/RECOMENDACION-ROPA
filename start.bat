@echo off
REM Script para iniciar la aplicación Flask PWA

echo.
echo ====================================
echo  Outfit Recommender - Flask PWA
echo ====================================
echo.

REM Verificar si está en la carpeta correcta
if not exist "backend\app.py" (
    echo Error: Asegúrate de ejecutar este script desde la raíz del proyecto
    pause
    exit /b 1
)

REM Activar entorno virtual
echo Activando entorno virtual...
call venv\Scripts\activate.bat

if errorlevel 1 (
    echo Error: No se pudo activar el entorno virtual
    echo Por favor, crea el entorno virtual primero:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r backend\requirements.txt
    pause
    exit /b 1
)

REM Ir a la carpeta backend
cd backend

REM Establecer variables de entorno
set FLASK_APP=app.py
set FLASK_ENV=development
set FLASK_DEBUG=1

echo.
echo Iniciando servidor Flask...
echo La aplicación estará disponible en: http://localhost:5000
echo.
echo Presiona Ctrl+C para detener el servidor
echo.

REM Ejecutar la aplicación
python run.py

pause
