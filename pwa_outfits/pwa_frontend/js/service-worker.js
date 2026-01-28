/**
 * Service Worker para Outfit Recommender PWA
 */

const CACHE_NAME = 'outfit-recommender-v1';
const STATIC_ASSETS = [
    '/',
    '/index.html',
    '/manifest.json',
    '/css/styles.css',
    '/js/utils.js',
    '/js/api.js',
    '/js/ui.js',
    '/js/app.js'
];

// ==================== INSTALACIÓN ====================

self.addEventListener('install', (event) => {
    console.log('Service Worker: Installing...');
    
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            console.log('Service Worker: Caching static assets');
            return cache.addAll(STATIC_ASSETS).catch((error) => {
                console.warn('Some assets failed to cache:', error);
                // No fallar la instalación si algún asset no está disponible
            });
        })
    );
    
    self.skipWaiting();
});

// ==================== ACTIVACIÓN ====================

self.addEventListener('activate', (event) => {
    console.log('Service Worker: Activating...');
    
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((cacheName) => cacheName !== CACHE_NAME)
                    .map((cacheName) => {
                        console.log('Service Worker: Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    })
            );
        })
    );
    
    self.clients.claim();
});

// ==================== FETCH ====================

self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Ignorar solicitudes no GET
    if (request.method !== 'GET') {
        return;
    }

    // APIs: Network first, fallback to cache
    if (url.pathname.startsWith('/api/')) {
        event.respondWith(
            fetch(request)
                .then((response) => {
                    // Cachear respuesta exitosa
                    if (response.status === 200) {
                        const cacheResponse = response.clone();
                        caches.open(CACHE_NAME).then((cache) => {
                            cache.put(request, cacheResponse);
                        });
                    }
                    return response;
                })
                .catch(() => {
                    // Fallback a cache si offline
                    return caches.match(request).then((response) => {
                        if (response) {
                            console.log('Service Worker: Serving from cache:', request.url);
                            return response;
                        }
                        // Respuesta offline
                        return new Response(
                            JSON.stringify({ error: 'Offline - No cached data' }),
                            { status: 503, statusText: 'Service Unavailable' }
                        );
                    });
                })
        );
        return;
    }

    // Uploads: Network only
    if (url.pathname.startsWith('/uploads/')) {
        event.respondWith(fetch(request));
        return;
    }

    // Assets estáticos: Cache first, fallback to network
    event.respondWith(
        caches.match(request).then((response) => {
            if (response) {
                console.log('Service Worker: Serving from cache:', request.url);
                return response;
            }

            return fetch(request)
                .then((response) => {
                    // Cachear respuesta exitosa
                    if (response && response.status === 200) {
                        const cacheResponse = response.clone();
                        caches.open(CACHE_NAME).then((cache) => {
                            cache.put(request, cacheResponse);
                        });
                    }
                    return response;
                })
                .catch(() => {
                    // Retornar página offline si es HTML
                    if (request.headers.get('Accept').includes('text/html')) {
                        return caches.match('/index.html');
                    }
                    return new Response('Offline', { status: 503 });
                });
        })
    );
});

// ==================== BACKGROUND SYNC ====================

self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-data') {
        event.waitUntil(syncData());
    }
});

async function syncData() {
    // Sincronizar datos pendientes cuando vuelva la conexión
    try {
        // Obtener datos pendientes de IndexedDB o localStorage
        // Enviarlos al servidor
        console.log('Service Worker: Syncing data...');
    } catch (error) {
        console.error('Sync error:', error);
        throw error;
    }
}

// ==================== PUSH NOTIFICATIONS ====================

self.addEventListener('push', (event) => {
    if (!event.data) return;

    const data = event.data.json();
    const options = {
        body: data.body,
        icon: '/assets/icon-192.png',
        badge: '/assets/icon-96.png',
        tag: 'outfit-notification',
        requireInteraction: false
    };

    event.waitUntil(
        self.registration.showNotification(data.title || 'Outfit Recommender', options)
    );
});

self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    event.waitUntil(
        clients.matchAll({ type: 'window' }).then((clientList) => {
            // Verificar si hay una ventana abierta
            for (let i = 0; i < clientList.length; i++) {
                const client = clientList[i];
                if (client.url === '/' && 'focus' in client) {
                    return client.focus();
                }
            }
            // Si no, abrir una nueva
            if (clients.openWindow) {
                return clients.openWindow('/');
            }
        })
    );
});

console.log('Service Worker loaded');
