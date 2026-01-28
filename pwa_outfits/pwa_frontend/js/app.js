/**
 * Aplicación principal - Outfit Recommender PWA
 */

class OutfitRecommenderApp {
    constructor() {
        this.currentLocation = null;
        this.currentOutfit = null;
        this.init();
    }

    async init() {
        console.log('🚀 Inicializando Outfit Recommender PWA');

        // Registrar Service Worker
        this.registerServiceWorker();

        // Setup UI
        this.setupEventListeners();
        this.setupInstallPrompt();

        // Cargar datos iniciales
        await this.loadInitialData();
    }

    // ==================== SERVICE WORKER ====================

    async registerServiceWorker() {
        if ('serviceWorker' in navigator) {
            try {
                const registration = await navigator.serviceWorker.register('/sw.js');
                console.log('✅ Service Worker registrado:', registration);
            } catch (error) {
                console.warn('⚠️ Service Worker error:', error);
            }
        }
    }

    // ==================== INSTALL PROMPT ====================

    setupInstallPrompt() {
        let deferredPrompt;

        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            deferredPrompt = e;
            document.getElementById('installBtn').style.display = 'block';
        });

        document.getElementById('installBtn').addEventListener('click', async () => {
            if (deferredPrompt) {
                deferredPrompt.prompt();
                const { outcome } = await deferredPrompt.userChoice;
                console.log(`Instalación: ${outcome}`);
                deferredPrompt = null;
            }
        });
    }

    // ==================== EVENT LISTENERS ====================

    setupEventListeners() {
        // Navigation tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const tabName = btn.getAttribute('data-tab');
                UIManager.showTab(tabName);
            });
        });

        // Upload garment
        ImageUploadManager.setupUploadArea('uploadArea', 'imageInput');
        document.getElementById('imageInput').addEventListener('change', (e) => {
            ImageUploadManager.handleFileSelect(e, (file) => this.uploadGarment(file));
        });

        // Generate outfit
        document.getElementById('generateBtn')?.addEventListener('click', () => this.generateOutfit());

        // Outfit feedback
        document.getElementById('likeBtn')?.addEventListener('click', () => this.submitFeedback('like'));
        document.getElementById('dislikeBtn')?.addEventListener('click', () => this.submitFeedback('dislike'));

        // Filters
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', () => this.applyFilter(btn.getAttribute('data-filter')));
        });

        // Clear data
        document.getElementById('clearBtn')?.addEventListener('click', () => this.clearAllData());

        // Auto-load today's outfit
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                this.loadTodayOutfit();
            }
        });
    }

    // ==================== DATOS INICIALES ====================

    async loadInitialData() {
        try {
            // Cargar outfit de hoy
            await this.loadTodayOutfit();

            // Cargar guardarropa
            await this.loadGarments();

            // Cargar estadísticas
            await this.loadStatistics();
        } catch (error) {
            console.error('Error loading initial data:', error);
        }
    }

    // ==================== OUTFIT DEL DÍA ====================

    async loadTodayOutfit() {
        const weatherSection = document.getElementById('weatherSection');
        const outfitSection = document.getElementById('outfitSection');

        try {
            // Obtener ubicación (usar Bolivia como default)
            let location;
            try {
                location = await LocationManager.getLocation();
            } catch (e) {
                // Si falla, usar La Paz, Bolivia
                console.warn('Could not get location, using Bolivia (La Paz) as default');
                location = {
                    latitude: -16.5,
                    longitude: -68.15,
                    accuracy: 0
                };
            }
            
            this.currentLocation = location;
            console.log('Location:', location);

            // Mostrar que obtenemos clima
            weatherSection.innerHTML = `
                <div class="loading">
                    <div class="spinner"></div>
                    <p>Obteniendo clima...</p>
                </div>
            `;

            // Obtener outfit de hoy
            let response;
            try {
                response = await api.getTodayOutfit();
            } catch (apiError) {
                console.warn('API error getting today outfit:', apiError);
                response = { success: false, error: 'Could not fetch today outfit' };
            }
            console.log('getTodayOutfit response:', response);

            if (response && response.success && response.outfit) {
                // Existe outfit para hoy
                this.currentOutfit = response.outfit;
                this.displayOutfit(response.outfit);
                outfitSection.style.display = 'block';
            } else {
                // No hay outfit de hoy, GENERAR AUTOMÁTICAMENTE
                console.log('No outfit found, generating automatically...');
                weatherSection.innerHTML = `
                    <div class="loading">
                        <div class="spinner"></div>
                        <p>Generando outfit para hoy...</p>
                    </div>
                `;
                outfitSection.style.display = 'none';
                
                await this.generateOutfit();
            }
        } catch (error) {
            console.error('Error loading today outfit:', error);
            
            // Si hay ubicación, intentar generar directamente
            if (this.currentLocation) {
                weatherSection.innerHTML = `
                    <div class="loading">
                        <div class="spinner"></div>
                        <p>Generando outfit automáticamente...</p>
                    </div>
                `;
                
                try {
                    await this.generateOutfit();
                } catch (genError) {
                    console.error('Generation error:', genError);
                    weatherSection.innerHTML = `
                        <div class="loading">
                            <p style="color: var(--danger-color);">⚠️ Error: ${genError.message}</p>
                            <button onclick="outfitApp.loadTodayOutfit()" style="margin-top: 12px; padding: 8px 16px; background: var(--primary-color); color: white; border: none; border-radius: 4px; cursor: pointer;">Reintentar</button>
                        </div>
                    `;
                }
            } else {
                weatherSection.innerHTML = `
                    <div class="loading">
                        <p style="color: var(--danger-color);">⚠️ ${error.message}</p>
                        <button onclick="outfitApp.loadTodayOutfit()" style="margin-top: 12px; padding: 8px 16px; background: var(--primary-color); color: white; border: none; border-radius: 4px; cursor: pointer;">Reintentar</button>
                    </div>
                `;
            }
        }
    }

    displayOutfit(outfit) {
        UIManager.showWeather(outfit.weather);
        UIManager.showOutfitItems(outfit.items);
        UIManager.showExplanation(outfit.explanation);
        UIManager.updateScoreBar(outfit.score);
    }

    async generateOutfit() {
        if (!this.currentLocation) {
            const msg = 'Necesitamos tu ubicación para generar un outfit';
            console.error(msg);
            throw new Error(msg);
        }

        console.log('Generating outfit with location:', this.currentLocation);
        
        const btn = document.getElementById('generateBtn');
        if (btn) {
            btn.textContent = '⏳ Generando...';
            btn.disabled = true;
        }

        try {
            const response = await api.generateOutfit(
                this.currentLocation.latitude,
                this.currentLocation.longitude
            );

            console.log('generateOutfit response:', response);

            if (response.success) {
                this.currentOutfit = response.outfit;
                this.displayOutfit(response.outfit);
                document.getElementById('outfitSection').style.display = 'block';
                if (btn) btn.style.display = 'none';
                NotificationManager.show('✅ Outfit generado exitosamente', 'success');
                return response;
            } else {
                const errorMsg = response.error || response.details?.reason || 'No se pudo generar el outfit';
                throw new Error(errorMsg);
            }
        } catch (error) {
            console.error('Error generating outfit:', error);
            const errorText = error.message || 'Error desconocido';
            
            document.getElementById('outfitSection').innerHTML = `
                <div class="loading">
                    <p style="color: var(--danger-color);">⚠️ ${errorText}</p>
                    <button onclick="outfitApp.generateOutfit()" style="margin-top: 12px; padding: 8px 16px; background: var(--primary-color); color: white; border: none; border-radius: 4px; cursor: pointer;">Reintentar</button>
                </div>
            `;
            document.getElementById('outfitSection').style.display = 'block';
            throw error;
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = '🎯 Generar nuevo outfit';
            }
        }
    }

    async submitFeedback(feedback) {
        if (!this.currentOutfit) return;

        try {
            await api.outfitFeedback(this.currentOutfit.id, feedback);
            const message = feedback === 'like' ? '👍 ¡Nos alegra!' : '👎 Lo tendremos en cuenta';
            NotificationManager.show(message, 'success');
        } catch (error) {
            NotificationManager.show('Error guardando feedback', 'error');
        }
    }

    // ==================== GUARDARROPA ====================

    async uploadGarment(file) {
        const uploadArea = document.getElementById('uploadArea');
        UIManager.setLoading('uploadArea', true);

        try {
            const response = await api.uploadGarment(file);
            
            if (response.success) {
                NotificationManager.show('👕 Prenda agregada correctamente', 'success');
                document.getElementById('imageInput').value = '';
                await this.loadGarments();
            }
        } catch (error) {
            NotificationManager.show(`Error: ${error.message}`, 'error');
            console.error('Error uploading garment:', error);
        } finally {
            UIManager.setLoading('uploadArea', false);
        }
    }

    async loadGarments() {
        try {
            const response = await api.listGarments();
            
            if (response.success && response.count > 0) {
                const html = response.garments
                    .map(g => UIManager.renderGarment(g))
                    .join('');
                document.getElementById('garmentsList').innerHTML = html;
                document.getElementById('emptyWardrobe').style.display = 'none';

                // Setup delete listeners
                document.querySelectorAll('.item-card').forEach(card => {
                    card.addEventListener('click', (e) => {
                        if (e.ctrlKey || e.metaKey) {
                            const id = card.getAttribute('data-id');
                            this.deleteGarment(id);
                        }
                    });
                });
            } else {
                document.getElementById('garmentsList').innerHTML = '';
                document.getElementById('emptyWardrobe').style.display = 'block';
            }
        } catch (error) {
            console.error('Error loading garments:', error);
        }
    }

    async deleteGarment(id) {
        if (!confirm('¿Estás seguro de que deseas eliminar esta prenda?')) return;

        try {
            await api.deleteGarment(id);
            NotificationManager.show('Prenda eliminada', 'success');
            await this.loadGarments();
        } catch (error) {
            NotificationManager.show('Error eliminando prenda', 'error');
        }
    }

    applyFilter(filter) {
        // Implementar lógica de filtros
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.classList.toggle('active', btn.getAttribute('data-filter') === filter);
        });
    }

    // ==================== HISTORIAL ====================

    async loadHistory() {
        try {
            const response = await api.getOutfitHistory();
            
            if (response.success && response.count > 0) {
                const html = response.outfits
                    .map(o => UIManager.renderHistoryItem(o))
                    .join('');
                document.getElementById('historyList').innerHTML = html;
                document.getElementById('emptyHistory').style.display = 'none';
            } else {
                document.getElementById('historyList').innerHTML = '';
                document.getElementById('emptyHistory').style.display = 'block';
            }
        } catch (error) {
            console.error('Error loading history:', error);
        }
    }

    // ==================== ESTADÍSTICAS ====================

    async loadStatistics() {
        try {
            const response = await api.getStatistics();
            
            if (response.success) {
                const stats = response.statistics;
                document.getElementById('statGarments').textContent = stats.total_garments;
                document.getElementById('statOutfits').textContent = stats.total_outfits;
            }
        } catch (error) {
            console.error('Error loading statistics:', error);
        }
    }

    // ==================== DATOS ====================

    async clearAllData() {
        if (!confirm('⚠️ Esto eliminará todos tus datos. ¿Estás seguro?')) return;

        try {
            StorageManager.clear();
            IndexedDB.clear?.().catch(() => {}); // Si hay IndexedDB
            NotificationManager.show('Datos eliminados', 'success');
            location.reload();
        } catch (error) {
            NotificationManager.show('Error eliminando datos', 'error');
        }
    }
}

// ==================== INICIALIZACIÓN ====================

let app;

document.addEventListener('DOMContentLoaded', () => {
    app = new OutfitRecommenderApp();

    // Navegar a pestaña desde URL
    const urlParams = new URLSearchParams(window.location.search);
    const mode = urlParams.get('mode');
    if (mode) {
        UIManager.showTab(mode);
    }
});

// Recargar historial cuando se accede a esa pestaña
document.addEventListener('click', (e) => {
    if (e.target.closest('[data-tab="history"]')) {
        app.loadHistory();
    }
});
