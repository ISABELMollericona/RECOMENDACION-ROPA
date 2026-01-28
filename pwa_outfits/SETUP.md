# 👗 Outfit Recommender PWA - Guía de Instalación

## Requisitos Previos

- Python 3.8+
- pip (gestor de paquetes de Python)
- Git

## Instalación del Backend

### 1. Clonar el repositorio

```bash
cd pwa_outfits
cd pwa_backend
```

### 2. Crear entorno virtual

```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env y añadir:
# - WEATHER_API_KEY (desde https://openweathermap.org/api)
# - SECRET_KEY (usar un valor aleatorio fuerte)
```

### 5. Inicializar base de datos

```bash
flask db upgrade  # Si usas migraciones
# o simplemente ejecutar la app que creará las tablas
```

### 6. Ejecutar el servidor

```bash
python run.py
```

El servidor estará disponible en: `http://localhost:5000`

## Instalación del Frontend

El frontend es automáticamente servido por Flask en `/`. No necesita instalación adicional.

Accede a:
- 🏠 PWA: `http://localhost:5000/`
- 📱 Manifest: `http://localhost:5000/manifest.json`
- 🔄 Service Worker: `http://localhost:5000/sw.js`

## Estructura del Proyecto

```
pwa_outfits/
├── pwa_backend/
│   ├── config.py                 # Configuración de Flask
│   ├── models/
│   │   └── database.py          # Modelos SQLAlchemy
│   ├── utils/
│   │   ├── weather_service.py   # Integración con clima
│   │   ├── image_processor.py   # Procesamiento de imágenes
│   │   └── outfit_generator.py  # Motor de recomendaciones
│   ├── ai_models/
│   │   └── classifier.py        # Clasificador de prendas
│   ├── app.py                   # Aplicación Flask principal
│   ├── run.py                   # Entry point
│   ├── requirements.txt          # Dependencias Python
│   └── .env.example             # Variables de entorno
│
└── pwa_frontend/
    ├── index.html               # Interfaz PWA
    ├── manifest.json            # Configuración PWA
    ├── css/
    │   └── styles.css           # Estilos responsive
    └── js/
        ├── utils.js             # Utilidades (Storage, Location, etc.)
        ├── api.js               # Cliente API
        ├── ui.js                # Gestor de UI
        ├── app.js               # Lógica principal
        └── service-worker.js    # Service Worker

```

## Uso de la Aplicación

### 1. Pestaña "Hoy"

- Muestra el clima actual
- Generador automático de outfits basados en clima y ubicación
- Feedback rápido (👍 me gusta / 👎 no me gusta)

### 2. Pestaña "Guardarropa"

- Subir nuevas prendas (arrastra y suelta o click)
- Clasificación automática con IA
- Galería filtrable por tipo de prenda
- Eliminar prendas (Ctrl+Click)

### 3. Pestaña "Historial"

- Ver todos los outfits generados
- Fecha y clima de cada recomendación
- Histórico de prendas usadas

### 4. Pestaña "Ajustes"

- Estadísticas de uso
- Información de la app
- Limpiar datos locales
- Instalar como PWA

## APIs Disponibles

### Prendas

```bash
# Subir prenda
POST /api/garments
Content-Type: multipart/form-data
Body: { file: <image> }

# Listar prendas
GET /api/garments

# Obtener prenda específica
GET /api/garments/<id>

# Eliminar prenda
DELETE /api/garments/<id>
```

### Outfits

```bash
# Generar outfit
POST /api/outfits/generate
Body: { latitude: <float>, longitude: <float> }

# Outfit de hoy
GET /api/outfits/today

# Historial
GET /api/outfits/history?limit=10

# Feedback
POST /api/outfits/<id>/feedback
Body: { feedback: "like" | "dislike" }
```

### Clima

```bash
GET /api/weather?latitude=<float>&longitude=<float>
```

### Estadísticas

```bash
GET /api/statistics
```

## Funcionalidades Principales

### ✅ Completadas

- ✅ Interfaz PWA responsive (4 pestañas)
- ✅ Uploader de prendas con drag-drop
- ✅ Clasificación automática de prendas con IA
- ✅ Generador de outfits basado en clima
- ✅ Integración con OpenWeatherMap
- ✅ Geolocalización automática
- ✅ Storage local con SQLite
- ✅ Service Worker para offline
- ✅ Sistema de feedback
- ✅ Estadísticas de uso

### 🔄 En Desarrollo

- 🔄 Modelos TensorFlow avanzados
- 🔄 Análisis de colores mejorado
- 🔄 Sincronización en nube (opcional)
- 🔄 Compartir outfits con otros usuarios

## Troubleshooting

### El servidor no inicia

```bash
# Limpiar caché de Python
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete

# Verificar que port no esté en uso
# En Windows: netstat -ano | findstr :5000
# En macOS/Linux: lsof -i :5000
```

### Errores de dependencias

```bash
# Actualizar pip
python -m pip install --upgrade pip

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Service Worker no funciona

- Limpiar caché del navegador
- Verificar que la URL sea HTTPS (excepto localhost)
- Abrir DevTools > Application > Service Workers

## Contacto & Soporte

Para reportar problemas, crear un issue en GitHub o contactar a:
- 📧 Email: sopporte@example.com
- 💬 Discord: [Link al servidor]

---

**Versión**: 1.0.0
**Última actualización**: 2024
**Licencia**: MIT
