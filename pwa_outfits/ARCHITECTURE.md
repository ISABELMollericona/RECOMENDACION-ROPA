# 🏗️ Outfit Recommender PWA - Arquitectura Técnica

## 📐 Visión General de Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENTE (Frontend)                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ index.html + CSS + JavaScript (PWA)                    │ │
│  │ ├─ UI Manager (Rendering & Interactions)              │ │
│  │ ├─ API Client (HTTP Communication)                    │ │
│  │ ├─ Utils (Storage, Location, Date, Notifications)    │ │
│  │ ├─ Service Worker (Offline & Caching)                │ │
│  │ └─ App Logic (Event Binding & State Management)       │ │
│  └────────────────────────────────────────────────────────┘ │
│                         │                                     │
│                    HTTP REST API                             │
│                         │                                     │
└─────────────────────────┼─────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                   SERVIDOR (Backend)                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Flask Application (app.py)                             │ │
│  │ ├─ Routes (15+ endpoints)                             │ │
│  │ ├─ Request Validation                                │ │
│  │ └─ Response Formatting                               │ │
│  └────────────────────────────────────────────────────────┘ │
│          │                  │                   │             │
│          ▼                  ▼                   ▼             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │ Utils Layer  │  │ Models Layer │  │ AI/ML Layer      │ │
│  ├──────────────┤  ├──────────────┤  ├──────────────────┤ │
│  │Weather       │  │Garment       │  │Classifier        │ │
│  │ImageProc     │  │Outfit        │  │(keyword-based)   │ │
│  │OutfitGen     │  │OutfitItem    │  │(TensorFlow-ready)│ │
│  │              │  │WeatherHistory│  │                  │ │
│  │              │  │Statistics    │  │                  │ │
│  └──────────────┘  └──────────────┘  └──────────────────┘ │
│         │                  │                   │             │
│         └──────────────────┼───────────────────┘             │
│                            │                                 │
│                  ┌─────────▼────────┐                        │
│                  │  SQLAlchemy ORM  │                        │
│                  └─────────┬────────┘                        │
│                            │                                 │
└────────────────────────────┼─────────────────────────────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │   SQLite Database   │
                  │   (outfits.db)      │
                  │                     │
                  │ ├─ Garments         │
                  │ ├─ Outfits          │
                  │ ├─ OutfitItems      │
                  │ ├─ WeatherHistory   │
                  │ └─ Statistics       │
                  └─────────────────────┘
```

## 🔄 Flujo de Datos - Caso de Uso: Generar Outfit

```
┌─────────────────────────────────────────────────────────────┐
│ 1. CLIENTE - Usuario hace click en "Generar Outfit"        │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. CLIENTE - Obtener ubicación (Geolocation API)           │
│    StorageManager.get('last_location') ||                 │
│    LocationManager.getLocation() → {lat, lon}             │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. CLIENTE → SERVIDOR - POST /api/outfits/generate         │
│    Payload: { latitude: float, longitude: float }         │
│    Headers: { Content-Type: application/json }            │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. SERVIDOR - Procesar solicitud en app.py                │
│    ├─ Validar parámetros                                 │
│    ├─ Obtener clima (WeatherService.get_weather)        │
│    └─ Llamar OutfitGenerator.generate_outfit()          │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. SERVIDOR - WeatherService                               │
│    ├─ Llamar OpenWeatherMap API                          │
│    ├─ Parsear respuesta                                 │
│    ├─ Clasificar condición (freezing/cold/mild/hot)   │
│    └─ Retornar { temp, condition, humidity }           │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. SERVIDOR - OutfitGenerator.generate_outfit()            │
│    ├─ Leer WEATHER_RULES[condition]                    │
│    ├─ Obtener prendas de BD por tipo requerido         │
│    ├─ Validar combinación de colores                   │
│    ├─ Calcular score (0-100)                           │
│    ├─ Generar explicación natural                      │
│    └─ Retornar { items[], score, explanation }         │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. SERVIDOR - Guardar en BD (SQLAlchemy)                   │
│    ├─ Create Outfit record                             │
│    ├─ Create OutfitItem records (FK to Garment)        │
│    ├─ Create WeatherHistory record                     │
│    └─ Update Statistics                                 │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 8. SERVIDOR → CLIENTE - JSON Response                      │
│    {                                                       │
│      "success": true,                                    │
│      "outfit": {                                         │
│        "id": 123,                                        │
│        "items": [...],                                  │
│        "weather": {...},                                │
│        "score": 87,                                     │
│        "explanation": "..."                             │
│      }                                                   │
│    }                                                     │
└─────────────────────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────────────────────┐
│ 9. CLIENTE - UIManager renderiza resultado                │
│    ├─ showWeather(weather)                             │
│    ├─ showOutfitItems(items)                           │
│    ├─ showExplanation(explanation)                     │
│    ├─ updateScoreBar(score)                            │
│    └─ Mostrar botones de feedback                      │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Estructura de Directorios

```
pwa_outfits/
│
├── pwa_backend/                          # Python Flask Backend
│   ├── config.py                         # Configuración de Flask
│   │   └─ Config (dev/prod/test)
│   │   └─ DATABASE_URL, API keys, etc.
│   │
│   ├── models/
│   │   └── database.py                   # ORM Models (SQLAlchemy)
│   │       ├─ Garment (id, name, type, color, style, season, confidence, path)
│   │       ├─ Outfit (id, date, weather, score, explanation)
│   │       ├─ OutfitItem (id, outfit_id, garment_id, reasoning)
│   │       ├─ WeatherHistory (id, date, temp, condition, humidity)
│   │       └─ StatisticsModel (id, total_garments, total_outfits, last_update)
│   │
│   ├── utils/                            # Business Logic
│   │   ├── weather_service.py            # OpenWeatherMap Integration
│   │   │   ├─ WeatherService.get_weather(lat, lon)
│   │   │   ├─ classify_weather_condition()
│   │   │   └─ WEATHER_RULES dict
│   │   │
│   │   ├── image_processor.py            # Image Processing
│   │   │   ├─ ImageProcessor.load_image(path)
│   │   │   ├─ extract_dominant_color()
│   │   │   ├─ segment_garment()
│   │   │   └─ save_image()
│   │   │
│   │   └── outfit_generator.py           # Recommendation Engine
│   │       ├─ OutfitGenerator.generate_outfit()
│   │       ├─ _find_garment()
│   │       ├─ _validate_color_combination()
│   │       ├─ _calculate_outfit_score()
│   │       ├─ _generate_explanation()
│   │       ├─ WEATHER_RULES dict
│   │       └─ COLOR_COMBINATIONS dict
│   │
│   ├── ai_models/                       # Machine Learning
│   │   └── classifier.py                # Clothing Classifier
│   │       ├─ GarmentClassifier.classify()
│   │       ├─ _classify_garment_type()
│   │       ├─ _classify_style()
│   │       ├─ _classify_season()
│   │       ├─ GARMENT_TYPES dict
│   │       ├─ COLORS list
│   │       └─ STYLES list
│   │
│   ├── app.py                           # Main Flask Application
│   │   ├─ create_app() factory
│   │   ├─ Routes:
│   │   │  ├─ GET / (index.html)
│   │   │  ├─ GET /manifest.json
│   │   │  ├─ GET /sw.js
│   │   │  ├─ GET /api/garments
│   │   │  ├─ POST /api/garments
│   │   │  ├─ GET /api/garments/<id>
│   │   │  ├─ DELETE /api/garments/<id>
│   │   │  ├─ POST /api/outfits/generate
│   │   │  ├─ GET /api/outfits/today
│   │   │  ├─ GET /api/outfits/history
│   │   │  ├─ POST /api/outfits/<id>/feedback
│   │   │  ├─ GET /api/weather
│   │   │  └─ GET /api/statistics
│   │   └─ Error handlers (404, 500)
│   │
│   ├── run.py                           # Entry Point
│   │   └─ Flask development server starter
│   │
│   ├── requirements.txt                 # Python Dependencies
│   │   ├─ Flask, Flask-SQLAlchemy, Flask-CORS
│   │   ├─ Pillow, opencv-python, numpy
│   │   ├─ requests
│   │   └─ python-dotenv
│   │
│   ├── .env.example                     # Configuration Template
│   │   ├─ FLASK_ENV, SECRET_KEY
│   │   ├─ DATABASE_URL
│   │   ├─ WEATHER_API_KEY
│   │   └─ CORS_ORIGINS
│   │
│   ├── uploads/                         # Uploaded Images
│   │   └─ [garment images stored here]
│   │
│   └── instance/                        # Instance folder
│       └─ outfits.db                    # SQLite Database
│
├── pwa_frontend/                         # Frontend (Static Files)
│   ├── index.html                       # Main PWA Application
│   │   └─ 4-tab interface:
│   │      ├─ Tab 1: Hoy (Today's outfit + weather)
│   │      ├─ Tab 2: Guardarropa (Wardrobe management)
│   │      ├─ Tab 3: Historial (Outfit history)
│   │      └─ Tab 4: Ajustes (Settings)
│   │
│   ├── manifest.json                   # PWA Configuration
│   │   ├─ name, short_name
│   │   ├─ start_url, display mode (standalone)
│   │   ├─ theme_color (#6B4CE8)
│   │   ├─ icons (192x192, 512x512)
│   │   └─ screenshots
│   │
│   ├── css/
│   │   └── styles.css                  # Main Stylesheet
│   │       ├─ CSS Variables (colors, shadows, transitions)
│   │       ├─ Mobile-first responsive design
│   │       ├─ Dark mode support
│   │       ├─ Safe area insets for notch devices
│   │       ├─ Components (cards, buttons, inputs, etc.)
│   │       └─ Animations (fadeIn, slideUp, spin)
│   │
│   └── js/
│       ├── utils.js                   # Utility Classes
│       │   ├─ StorageManager (localStorage wrapper)
│       │   ├─ LocationManager (Geolocation API)
│       │   ├─ DateUtils (Formatting & comparisons)
│       │   ├─ NotificationManager (Toast notifications)
│       │   ├─ FileManager (File validation & formatting)
│       │   └─ CacheManager (Cache API wrapper)
│       │
│       ├── api.js                    # API Client
│       │   ├─ APIClient class
│       │   ├─ uploadGarment()
│       │   ├─ listGarments()
│       │   ├─ generateOutfit()
│       │   ├─ getTodayOutfit()
│       │   ├─ getOutfitHistory()
│       │   ├─ outfitFeedback()
│       │   ├─ getWeather()
│       │   └─ getStatistics()
│       │
│       ├── ui.js                    # UI Management
│       │   ├─ UIManager class
│       │   │   ├─ showTab()
│       │   │   ├─ renderGarment()
│       │   │   ├─ renderOutfitItem()
│       │   │   ├─ renderHistoryItem()
│       │   │   ├─ showWeather()
│       │   │   ├─ showOutfitItems()
│       │   │   ├─ showExplanation()
│       │   │   └─ updateScoreBar()
│       │   │
│       │   └─ ImageUploadManager class
│       │       ├─ setupUploadArea()
│       │       └─ handleFileSelect()
│       │
│       ├── app.js                   # Application Core Logic
│       │   ├─ OutfitRecommenderApp class
│       │   ├─ registerServiceWorker()
│       │   ├─ setupEventListeners()
│       │   ├─ loadInitialData()
│       │   ├─ loadTodayOutfit()
│       │   ├─ generateOutfit()
│       │   ├─ uploadGarment()
│       │   ├─ loadGarments()
│       │   ├─ loadHistory()
│       │   └─ loadStatistics()
│       │
│       └── service-worker.js        # Offline Support
│           ├─ Cache strategies
│           │   ├─ Cache-first for static assets
│           │   ├─ Network-first for APIs
│           │   └─ Fallback responses
│           ├─ Background sync
│           └─ Push notifications
│
├── SETUP.md                           # Installation Guide
├── ARCHITECTURE.md                    # This file
├── API.md                            # API Reference
├── README.md                         # Main README
└── .gitignore

```

## 🔌 Patrones de Integración

### 1. **Cliente → Servidor REST**
- Método: HTTP (GET, POST, DELETE)
- Formato: JSON
- Autenticación: Ninguna (local-only)
- CORS: Habilitado
- Timeout: 30 segundos

### 2. **Servidor → Base de Datos**
- ORM: SQLAlchemy
- Patrón: Active Record
- Relaciones: One-to-Many (Outfit → OutfitItems → Garments)
- Transacciones: Automáticas
- Migrations: Manual (crear_all en startup)

### 3. **Cliente → APIs Externas**
- **OpenWeatherMap**: HTTP REST (no autenticación requerida en frontend, optional en backend)
- **Geolocation**: HTML5 API (cliente solo)
- **Storage**: IndexedDB + localStorage (cliente)

## 🔒 Seguridad

### Backend
- ✅ CORS whitelist
- ✅ File validation (MIME, size)
- ✅ Input sanitization
- ⏳ CSRF protection (preparado)
- ⏳ Rate limiting (preparado)

### Frontend
- ✅ Content Security Policy (manifest)
- ✅ No almacenar datos sensibles
- ✅ HTTPS en producción
- ✅ Service Worker signature validation

### Base de Datos
- ✅ SQLite con file permissions
- ✅ No SQL injection (ORM)
- ✅ Validación de tipos

## ⚡ Rendimiento

### Optimizaciones Backend
- ✅ Caching de clima (15 minutos)
- ✅ Índices en DB
- ✅ Lazy loading de imágenes
- ✅ Compresión de respuestas
- ⏳ Query optimization

### Optimizaciones Frontend
- ✅ Minificación (producción)
- ✅ Lazy loading de JS
- ✅ Service Worker caching
- ✅ Image optimization
- ✅ CSS variables para temas
- ⏳ Code splitting

## 🧪 Testing

Estructura de tests (preparada para implementación):

```
tests/
├── unit/
│   ├── test_classifier.py
│   ├── test_weather_service.py
│   ├── test_outfit_generator.py
│   └── test_image_processor.py
│
├── integration/
│   ├── test_api_garments.py
│   ├── test_api_outfits.py
│   └── test_db_models.py
│
└── e2e/
    ├── test_user_flow.py
    └── test_offline_behavior.py
```

## 📊 Diagrama de Relaciones - BD

```
Garment (1)
├── id: int PK
├── name: str
├── type: str (camisa, pantalón, etc.)
├── color: str
├── style: str (casual, formal, etc.)
├── season: str
├── confidence: float (0-1)
├── path: str (ruta imagen)
├── created_at: datetime
└── ← OutfitItem (N)

Outfit (1)
├── id: int PK
├── date: datetime
├── weather_condition: str
├── temperature: float
├── score: float (0-100)
├── explanation: text
├── user_feedback: str (like/dislike)
└── ← OutfitItem (N)

OutfitItem (N)
├── id: int PK
├── outfit_id: int FK → Outfit
├── garment_id: int FK → Garment
└── reasoning: text

WeatherHistory (1)
├── id: int PK
├── date: datetime
├── temperature: float
├── condition: str
└── humidity: float

StatisticsModel (1)
├── id: int PK
├── total_garments: int
├── total_outfits: int
└── last_update: datetime
```

## 🚀 Pipeline de Deployment

```
Development
    ↓
Testing (pytest)
    ↓
Staging (mismo código)
    ↓
Production (Gunicorn + nginx)

Opcionales:
- Docker containerization
- GitHub Actions CI/CD
- Blue-green deployment
- Rollback capability
```

## 📝 Convenciones de Código

### Python
- Style: PEP 8
- Docstrings: Google style
- Type hints: Recomendado
- Logging: stdlib logging

### JavaScript
- Style: ES6+
- Naming: camelCase para variables/funciones
- Classes: PascalCase
- Async: Async/await, promises

### HTML/CSS
- BEM para clases CSS
- Semantic HTML5
- Mobile-first media queries
- CSS variables para theming

---

**Versión**: 1.0.0
**Última actualización**: 2024
