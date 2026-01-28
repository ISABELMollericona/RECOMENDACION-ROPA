# 🚀 Quick Start Guide - Outfit Recommender PWA

## 5-Minuto Setup

### Paso 1: Clonar/Descargar
```bash
# Ya deberías estar en c:\Users\MOLLERICONA\Downloads\PROYECTO IA UPDS\pwa_outfits
cd pwa_outfits
```

### Paso 2: Ejecutar Script de Instalación

**Windows:**
```bash
setup.bat
```

**macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

### Paso 3: Configurar API Key

1. Abrir `pwa_backend/.env`
2. Ir a https://openweathermap.org/api
3. Registrarse (gratis)
4. Copiar API key
5. Pegar en `.env`:
```
WEATHER_API_KEY=tu_api_key_aqui
```

### Paso 4: Ejecutar Servidor

```bash
cd pwa_backend
source venv/bin/activate  # o: venv\Scripts\activate en Windows
python run.py
```

### Paso 5: Abrir en Navegador

```
http://localhost:5000
```

---

## 🎯 Primer Uso - Paso a Paso

### 1. Permitir Ubicación (Automático)
- El navegador pedirá permiso
- Hacer click en "Permitir"

### 2. Subir Prendas
- Ir a pestaña "Guardarropa" 👗
- Click en upload área o arrastra imágenes
- Esperar a que se procesen y clasifiquen

**Necesitas:** Mínimo 3 prendas

### 3. Generar Outfit
- Ir a pestaña "Hoy" 🎯
- Ver clima actual
- Click en "Generar outfit"
- Esperar 2-5 segundos

### 4. Ver Resultado
- Outfit recomendado aparece
- Diferentes prendas por clima
- Score de 0-100
- Explicación de por qué se recomienda

### 5. Dar Feedback
- 👍 Me gusta - Registra preferencia
- 👎 No me gusta - Aprende de tu feedback

---

## 🎨 Características Clave

### Pestaña "Hoy" 🌤️
```
┌─────────────────────────────────┐
│ Clima: 12°C, Nublado            │
├─────────────────────────────────┤
│                                 │
│  Outfit recomendado:            │
│  ┌─────────┬─────────┐          │
│  │ Suéter  │Pantalón │          │
│  │ Gris    │ Negro   │          │
│  └─────────┴─────────┘          │
│                                 │
│  Score: 87/100                  │
│  [Explicación natural...]       │
│                                 │
│  👍 Me gusta  👎 No me gusta    │
└─────────────────────────────────┘
```

### Pestaña "Guardarropa" 👕
```
Subir prendas:
├─ Arrastra imágenes aquí
├─ O haz click para seleccionar
├─ Soporta: JPEG, PNG, WebP
└─ Máx: 16 MB

Filtros:
├─ Todos
├─ Camisas
├─ Pantalones
├─ Vestidos
└─ Otros
```

### Pestaña "Historial" 📚
```
Todos los outfits generados:
├─ 15 Enero: 87 puntos ✓
├─ 14 Enero: 92 puntos ✓
├─ 13 Enero: 78 puntos
└─ ... más resultados
```

### Pestaña "Ajustes" ⚙️
```
Estadísticas:
├─ Total de prendas: 25
├─ Outfits generados: 15
└─ Score promedio: 84

Acciones:
├─ 📱 Instalar como app
├─ 🗑️ Limpiar todos los datos
└─ ℹ️ Acerca de...
```

---

## 🔧 Troubleshooting Rápido

### El servidor no inicia
```bash
# Verificar puerto en uso
netstat -ano | findstr :5000  # Windows
lsof -i :5000                  # macOS/Linux

# Cambiar puerto en config.py
PORT=5001
```

### Service Worker offline
```bash
# Limpiar caché
DevTools > Application > Clear site data

# O abrir en nueva ventana privada
```

### API de clima no funciona
```bash
# Verificar API key
cat .env | grep WEATHER_API_KEY

# O editar manualmente
.env → WEATHER_API_KEY=tu_key
```

### Imágenes no se cargan
```bash
# Crear carpeta uploads
mkdir pwa_backend/uploads

# Verificar permisos
chmod 755 pwa_backend/uploads
```

---

## 📱 Instalar como App

### Android (Chrome)
1. Abrir http://localhost:5000 en Chrome
2. Menu (⋮) → "Instalar app"
3. Confirmar
4. App aparece en pantalla de inicio

### iOS (Safari)
1. Abrir http://localhost:5000 en Safari
2. Compartir → "Agregar a pantalla de inicio"
3. Confirmar
4. App en home screen

### Desktop
1. Abrir en navegador
2. Ícono "Instalar" (arriba derecha)
3. Confirmar
4. App ejecutable de escritorio

---

## 🌐 URLs Importantes

| URL | Propósito |
|-----|-----------|
| `http://localhost:5000/` | PWA Principal |
| `http://localhost:5000/manifest.json` | Configuración PWA |
| `http://localhost:5000/api/garments` | API de prendas |
| `http://localhost:5000/api/outfits/generate` | Generar outfit |
| `http://localhost:5000/api/statistics` | Estadísticas |

---

## 💡 Tips de Uso

### Para Mejores Outfits
✅ Subir variedad de prendas
✅ De diferentes colores
✅ De diferentes estilos
✅ Para diferentes temperaturas
✅ Al menos 1 de cada tipo

### Combos Recomendados
- Camisa + Pantalón + Zapatos
- Vestido + Abrigo + Accesorios
- Suéter + Pantalón + Botas
- Camiseta + Shorts + Zapatillas

### Activar Dark Mode
- Sistema operativo: Configurar dark mode
- App lo detecta automáticamente

### Offline Mode
- Funciona 100% sin conexión
- Usa últimas prendas guardadas
- Usa última ubicación guardada
- Sincroniza cuando hay conexión

---

## 🎓 Ejemplos de Prendas para Subir

```
Básicas (Essentials):
├─ Camiseta blanca
├─ Camiseta negra
├─ Pantalón azul
├─ Pantalón negro
└─ Zapatos neutrales

Por Clima:
├─ Suéter para frío
├─ Abrigo para muy frío
├─ Shorts para calor
├─ Falda para calor
└─ Impermeable para lluvia

Estilos:
├─ Casual: jeans, camisetas
├─ Formal: traje, corbata
├─ Deportivo: lycra, zapatillas
├─ Elegante: vestido, tacones
└─ Bohemio: faldas, blusas
```

---

## ⚡ Atajos Útiles

### Teclado
- Tab: Navegar entre elementos
- Enter: Activar botones
- Ctrl+Click: Eliminar prenda
- Escape: Cerrar diálogos

### Navegación
- Tab 1: `?mode=today`
- Tab 2: `?mode=wardrobe`
- Tab 3: `?mode=history`
- Tab 4: `?mode=settings`

### Chrome DevTools
- F12: Abrir DevTools
- Ctrl+Shift+C: Inspect elemento
- Ctrl+Shift+J: Console
- Application: Ver Service Worker

---

## 🔐 Datos & Privacidad

### ¿Dónde se guardan los datos?
```
📱 Dispositivo local:
  ├─ SQLite: pwa_backend/instance/outfits.db
  ├─ localStorage: Navegador (pequeños datos)
  └─ Imágenes: pwa_backend/uploads/
```

### ¿Es seguro?
✅ Sí, todo está en tu dispositivo
✅ No se envía a servidores externos
✅ Solo clima se obtiene de OpenWeatherMap
✅ Tu ubicación solo se usa localmente

### Limpiar datos
- Pestaña "Ajustes" → Botón rojo "Limpiar datos"
- Ó: `localStorage.clear()` en consola

---

## 📊 Estadísticas

Después de usar 1 semana:

```
Métricas típicas:
├─ Prendas: 20-30
├─ Outfits generados: 7
├─ Score promedio: 80-90
├─ Color favorito: Azul/Negro
└─ Tipo favorito: Camiseta/Pantalón
```

---

## 🆘 Soporte Rápido

### Común
1. **Limpiar caché**: DevTools > Clear site data
2. **Reiniciar servidor**: Ctrl+C y `python run.py`
3. **Verificar conexión**: Ver DevTools > Network
4. **Revisar consola**: DevTools > Console para errores

### Logs
```bash
# Ver logs en terminal
# Buscar líneas con "ERROR" o "WARNING"

# En navegador
# F12 → Console tab
```

### Reset Completo
```bash
# 1. Detener servidor (Ctrl+C)
# 2. Eliminar BD
rm pwa_backend/instance/outfits.db

# 3. Reiniciar
python run.py

# 4. Limpiar caché navegador
DevTools > Application > Clear site data
```

---

## 🎉 ¡Listo!

Ya estás todo configurado. Disfruta generando outfits inteligentes 👗✨

### Próximos pasos
- [ ] Subir 10+ prendas
- [ ] Generar 5+ outfits
- [ ] Explorar historial
- [ ] Instalar como app
- [ ] Invitar a otros a probar

---

**¿Problemas?** Ver SETUP.md o ARCHITECTURE.md  
**¿Preguntas API?** Ver API.md  
**¿Código?** Ver PROJECT_SUMMARY.md

**Versión**: 1.0.0  
**Status**: ✅ Ready to Use
