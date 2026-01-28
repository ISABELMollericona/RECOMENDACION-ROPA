# 📚 API Reference - Outfit Recommender PWA

## Base URL

```
http://localhost:5000/api
```

## Autenticación

❌ **No requerida** - Sistema local-only sin autenticación

## Rate Limiting

⏳ Implementado en producción, ver ARCHITECTURE.md

## Formato de Respuestas

Todas las respuestas están en **JSON** con la siguiente estructura base:

```json
{
  "success": true,
  "message": "Descripción opcional",
  "data": {}
}
```

Errores:

```json
{
  "success": false,
  "error": "Mensaje de error",
  "status": 400
}
```

---

## 👕 Prendas (Garments)

### Subir Prenda

**Endpoint**: `POST /api/garments`

**Descripción**: Subir nueva prenda con clasificación automática por IA

**Content-Type**: `multipart/form-data`

**Body**:
```
file: <image> (JPEG, PNG, WebP - máx 16MB)
```

**Respuesta Exitosa (201)**:
```json
{
  "success": true,
  "garment": {
    "id": 1,
    "name": "Camisa Azul",
    "type": "camisa",
    "color": "azul",
    "style": "casual",
    "season": "primavera-verano",
    "confidence": 0.85,
    "path": "/uploads/garment_1.jpg",
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

**Posibles Errores**:
- `400` - Archivo no válido
- `413` - Archivo muy grande
- `500` - Error procesando imagen

**Ejemplo (JavaScript)**:
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/api/garments', {
  method: 'POST',
  body: formData
});

const data = await response.json();
```

---

### Listar Prendas

**Endpoint**: `GET /api/garments`

**Descripción**: Obtener todas las prendas del guardarropa

**Query Parameters**:
```
?type=camisa            # Filtrar por tipo
?style=casual           # Filtrar por estilo
?color=azul             # Filtrar por color
?season=verano          # Filtrar por temporada
?limit=50               # Número máximo de resultados
?offset=0               # Paginación
```

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "count": 2,
  "garments": [
    {
      "id": 1,
      "name": "Camisa Azul",
      "type": "camisa",
      "color": "azul",
      "style": "casual",
      "season": "primavera-verano",
      "confidence": 0.85,
      "path": "/uploads/garment_1.jpg",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

**Ejemplo (JavaScript)**:
```javascript
const response = await fetch('/api/garments?type=camisa');
const data = await response.json();

data.garments.forEach(garment => {
  console.log(`${garment.name} (${garment.color})`);
});
```

---

### Obtener Prenda Específica

**Endpoint**: `GET /api/garments/<id>`

**Descripción**: Obtener detalles de una prenda en particular

**URL Parameters**:
```
id: int - ID de la prenda
```

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "garment": {
    "id": 1,
    "name": "Camisa Azul",
    "type": "camisa",
    "color": "azul",
    "style": "casual",
    "season": "primavera-verano",
    "confidence": 0.85,
    "path": "/uploads/garment_1.jpg",
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

**Posibles Errores**:
- `404` - Prenda no encontrada

**Ejemplo (JavaScript)**:
```javascript
const garment = await fetch('/api/garments/1')
  .then(r => r.json())
  .then(d => d.garment);
```

---

### Eliminar Prenda

**Endpoint**: `DELETE /api/garments/<id>`

**Descripción**: Eliminar una prenda del guardarropa

**URL Parameters**:
```
id: int - ID de la prenda
```

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "message": "Prenda eliminada correctamente"
}
```

**Posibles Errores**:
- `404` - Prenda no encontrada
- `409` - Prenda usada en outfits activos

**Ejemplo (JavaScript)**:
```javascript
await fetch(`/api/garments/${id}`, { method: 'DELETE' });
```

---

## 🎯 Outfits

### Generar Outfit

**Endpoint**: `POST /api/outfits/generate`

**Descripción**: Generar outfit personalizado basado en clima y ubicación

**Content-Type**: `application/json`

**Body**:
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060
}
```

**Respuesta Exitosa (201)**:
```json
{
  "success": true,
  "outfit": {
    "id": 5,
    "date": "2024-01-15T10:30:00Z",
    "weather": {
      "temperature": 12,
      "condition": "cold",
      "description": "Nublado y frío"
    },
    "items": [
      {
        "id": 1,
        "name": "Suéter Gris",
        "type": "suéter",
        "color": "gris",
        "path": "/uploads/garment_1.jpg",
        "reasoning": "Abrigo perfecto para clima frío"
      },
      {
        "id": 3,
        "name": "Pantalón Negro",
        "type": "pantalón",
        "color": "negro",
        "path": "/uploads/garment_3.jpg",
        "reasoning": "Combina bien con gris oscuro"
      }
    ],
    "score": 87,
    "explanation": "Este outfit te mantiene abrigado en clima frío. La combinación gris-negro es clásica y elegante.",
    "user_feedback": null
  }
}
```

**Posibles Errores**:
- `400` - Parámetros inválidos
- `422` - No hay prendas suficientes en guardarropa
- `503` - API clima no disponible (usa fallback)

**Requisitos Previos**:
- Mínimo 3 prendas en guardarropa
- Permiso de geolocalización

**Ejemplo (JavaScript)**:
```javascript
const location = await LocationManager.getLocation();

const response = await api.generateOutfit(
  location.latitude,
  location.longitude
);

console.log(`Outfit generado con score ${response.outfit.score}`);
```

---

### Obtener Outfit de Hoy

**Endpoint**: `GET /api/outfits/today`

**Descripción**: Obtener el outfit generado hoy (si existe)

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "outfit": {
    "id": 5,
    "date": "2024-01-15T10:30:00Z",
    "weather": {...},
    "items": [...],
    "score": 87,
    "explanation": "...",
    "user_feedback": null
  }
}
```

**Respuesta No Encontrado (404)**:
```json
{
  "success": true,
  "outfit": null,
  "message": "No hay outfit para hoy"
}
```

**Ejemplo (JavaScript)**:
```javascript
const todayOutfit = await api.getTodayOutfit();

if (todayOutfit.outfit) {
  displayOutfit(todayOutfit.outfit);
} else {
  showGenerateButton();
}
```

---

### Historial de Outfits

**Endpoint**: `GET /api/outfits/history`

**Descripción**: Obtener todos los outfits generados

**Query Parameters**:
```
?limit=10       # Número de outfits (default: 10)
?offset=0       # Paginación
?start_date=    # Fecha inicio (ISO format)
?end_date=      # Fecha fin (ISO format)
```

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "count": 15,
  "outfits": [
    {
      "id": 15,
      "date": "2024-01-15T15:00:00Z",
      "weather": {...},
      "items": [...],
      "score": 92,
      "explanation": "...",
      "user_feedback": "like"
    }
  ]
}
```

**Ejemplo (JavaScript)**:
```javascript
const history = await api.getOutfitHistory(limit=7);

history.outfits.forEach(outfit => {
  console.log(`${outfit.date}: ${outfit.score} puntos`);
});
```

---

### Enviar Feedback

**Endpoint**: `POST /api/outfits/<id>/feedback`

**Descripción**: Registrar feedback del usuario sobre un outfit

**Content-Type**: `application/json`

**Body**:
```json
{
  "feedback": "like"
}
```

**Feedback Válido**:
- `"like"` - 👍 Me gusta
- `"dislike"` - 👎 No me gusta

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "message": "Feedback registrado",
  "outfit": {
    "id": 5,
    "user_feedback": "like"
  }
}
```

**Posibles Errores**:
- `400` - Feedback inválido
- `404` - Outfit no encontrado

**Ejemplo (JavaScript)**:
```javascript
await api.outfitFeedback(outfitId, 'like');
NotificationManager.show('👍 Feedback registrado', 'success');
```

---

## 🌤️ Clima

### Obtener Clima

**Endpoint**: `GET /api/weather`

**Descripción**: Obtener clima actual y guardarlo en historial

**Query Parameters**:
```
latitude: float    # Latitud (requerido)
longitude: float   # Longitud (requerido)
```

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "weather": {
    "temperature": 12,
    "condition": "cold",
    "description": "Nublado y frío",
    "humidity": 65,
    "wind_speed": 15,
    "location": {
      "latitude": 40.7128,
      "longitude": -74.0060,
      "city": "New York"
    },
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

**Condiciones Posibles**:
- `freezing` - Congelante (< 0°C)
- `cold` - Frío (0-10°C)
- `mild` - Templado (10-20°C)
- `warm` - Cálido (20-25°C)
- `hot` - Caliente (> 25°C)
- `rainy` - Lluvia
- `snowy` - Nieve
- `sunny` - Soleado

**Posibles Errores**:
- `400` - Parámetros inválidos
- `503` - API externa no disponible

**Ejemplo (JavaScript)**:
```javascript
const weather = await api.getWeather(
  location.latitude,
  location.longitude
);

console.log(`${weather.temperature}°C - ${weather.condition}`);
```

---

## 📊 Estadísticas

### Obtener Estadísticas

**Endpoint**: `GET /api/statistics`

**Descripción**: Obtener estadísticas de uso de la aplicación

**Respuesta Exitosa (200)**:
```json
{
  "success": true,
  "statistics": {
    "total_garments": 25,
    "total_outfits": 15,
    "avg_outfit_score": 84.5,
    "most_used_type": {
      "type": "camisa",
      "count": 12
    },
    "most_used_color": {
      "color": "azul",
      "count": 8
    },
    "favorite_outfit": {
      "id": 7,
      "score": 95
    },
    "last_generated": "2024-01-15T10:30:00Z"
  }
}
```

**Ejemplo (JavaScript)**:
```javascript
const stats = await api.getStatistics();

console.log(`Total prendas: ${stats.statistics.total_garments}`);
console.log(`Score promedio: ${stats.statistics.avg_outfit_score}`);
```

---

## 📁 Archivos Estáticos

### Obtener Imagen de Prenda

**Endpoint**: `GET /uploads/<filename>`

**Descripción**: Descargar imagen de una prenda subida

**Parámetros**:
```
filename: string - Nombre de archivo (ej: garment_1.jpg)
```

**Respuesta Exitosa (200)**:
```
Content-Type: image/jpeg
[Binary image data]
```

**Posibles Errores**:
- `404` - Archivo no encontrado

---

## 🔧 Configuración PWA

### Manifest

**Endpoint**: `GET /manifest.json`

**Descripción**: Configuración de instalación de PWA

**Respuesta (200)**:
```json
{
  "name": "Outfit Recommender",
  "short_name": "OutfitRecommender",
  "description": "PWA de recomendación de outfits con IA",
  "start_url": "/",
  "display": "standalone",
  "orientation": "portrait-primary",
  "theme_color": "#6B4CE8",
  "background_color": "#ffffff",
  "icons": [...]
}
```

---

### Service Worker

**Endpoint**: `GET /sw.js`

**Descripción**: Service Worker para soporte offline

**Características**:
- Cache-first para assets estáticos
- Network-first para APIs
- Background sync
- Push notifications

---

## 🚨 Códigos de Error

| Código | Significado | Solución |
|--------|-----------|----------|
| `200` | Exitoso | Todo bien ✅ |
| `201` | Creado | Recurso creado exitosamente |
| `400` | Bad Request | Verificar parámetros enviados |
| `404` | Not Found | Recurso no existe |
| `409` | Conflict | Recurso en uso, no se puede eliminar |
| `413` | Payload Too Large | Archivo demasiado grande |
| `422` | Unprocessable Entity | Datos válidos pero lógica falla |
| `500` | Server Error | Error interno, contactar admin |
| `503` | Service Unavailable | API externa no disponible |

---

## 💡 Ejemplos de Uso Completo

### Ejemplo 1: Flujo Completo

```javascript
// 1. Subir prenda
const file = document.getElementById('fileInput').files[0];
const garmentResult = await api.uploadGarment(file);
console.log('Prenda agregada:', garmentResult.garment.name);

// 2. Obtener ubicación
const location = await LocationManager.getLocation();

// 3. Generar outfit
const outfitResult = await api.generateOutfit(
  location.latitude,
  location.longitude
);

// 4. Mostrar resultado
console.log(`Outfit generado: ${outfitResult.outfit.score} puntos`);
console.log(`Recomendación: ${outfitResult.outfit.explanation}`);

// 5. Enviar feedback
await api.outfitFeedback(outfitResult.outfit.id, 'like');

// 6. Ver historial
const history = await api.getOutfitHistory();
console.log(`Total outfits: ${history.count}`);
```

### Ejemplo 2: Manejo de Errores

```javascript
try {
  const response = await api.generateOutfit(lat, lon);
  
  if (!response.success) {
    if (response.status === 422) {
      NotificationManager.show('Necesitas más prendas en tu guardarropa', 'warning');
    } else {
      NotificationManager.show(response.error, 'error');
    }
    return;
  }
  
  displayOutfit(response.outfit);
} catch (error) {
  console.error('Error API:', error);
  NotificationManager.show('Error de conexión', 'error');
}
```

---

## 🔐 Seguridad

### Headers de Seguridad
```
Content-Type: application/json
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
```

### Validación de Entrada
- Tipos MIME permitidos: JPEG, PNG, WebP
- Tamaño máximo: 16MB
- Parámetros: Validados en servidor

---

**Versión de API**: 1.0  
**Última actualización**: 2024  
**Soporte**: En pwa_backend/app.py
