/**
 * Funciones utilidad para la PWA
 */

class StorageManager {
    static set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('Storage error:', e);
        }
    }

    static get(key) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : null;
        } catch (e) {
            console.error('Storage error:', e);
            return null;
        }
    }

    static remove(key) {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.error('Storage error:', e);
        }
    }

    static clear() {
        try {
            localStorage.clear();
        } catch (e) {
            console.error('Storage error:', e);
        }
    }
}

class LocationManager {
    static async getLocation() {
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                reject(new Error('Geolocalización no soportada'));
                return;
            }

            const options = {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 300000  // 5 minutos
            };

            navigator.geolocation.getCurrentPosition(
                position => {
                    resolve({
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                        accuracy: position.coords.accuracy,
                        timestamp: position.timestamp
                    });
                },
                error => {
                    let message = 'Error obteniendo ubicación';
                    if (error.code === 1) message = 'Ubicación denegada';
                    else if (error.code === 2) message = 'Ubicación no disponible';
                    else if (error.code === 3) message = 'Tiempo agotado';
                    reject(new Error(message));
                },
                options
            );
        });
    }
}

class DateUtils {
    static formatDate(date) {
        const options = { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric' 
        };
        return new Date(date).toLocaleDateString('es-ES', options);
    }

    static formatTime(date) {
        return new Date(date).toLocaleTimeString('es-ES', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    static isToday(date) {
        const today = new Date();
        const d = new Date(date);
        return d.getDate() === today.getDate() &&
               d.getMonth() === today.getMonth() &&
               d.getFullYear() === today.getFullYear();
    }
}

class NotificationManager {
    static show(message, type = 'info', duration = 3000) {
        const toast = document.getElementById('toast');
        if (!toast) return;

        toast.textContent = message;
        toast.className = `toast show`;
        
        // Cambiar color según tipo
        const colors = {
            'success': '#4CAF50',
            'error': '#F44336',
            'warning': '#FF9800',
            'info': '#6B4CE8'
        };
        toast.style.background = colors[type] || colors['info'];

        setTimeout(() => {
            toast.classList.remove('show');
        }, duration);
    }
}

class FileManager {
    static async fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = reject;
            reader.readAsDataURL(file);
        });
    }

    static async isImageFile(file) {
        return file.type.startsWith('image/');
    }

    static formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    }
}

class CacheManager {
    static async cacheResponse(request, response) {
        try {
            const cache = await caches.open('v1');
            cache.put(request, response.clone());
        } catch (e) {
            console.warn('Cache error:', e);
        }
    }

    static async getCachedResponse(request) {
        try {
            return await caches.match(request);
        } catch (e) {
            console.warn('Cache error:', e);
            return null;
        }
    }
}
