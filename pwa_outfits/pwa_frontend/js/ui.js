/**
 * Gestión de interfaz de usuario
 */

class UIManager {
    // Mapeo de traducción de condiciones de clima
    static WEATHER_TRANSLATIONS = {
        'Clear': 'Despejado',
        'Sunny': 'Soleado',
        'Partly Cloudy': 'Parcialmente nublado',
        'Cloudy': 'Nublado',
        'Overcast': 'Cubierto',
        'Rain': 'Lluvia',
        'Rainy': 'Lluvioso',
        'Drizzle': 'Llovizna',
        'Thunderstorm': 'Tormenta eléctrica',
        'Storm': 'Tormenta',
        'Snow': 'Nieve',
        'Snowy': 'Nevado',
        'Fog': 'Niebla',
        'Mist': 'Bruma',
        'Wind': 'Viento',
        'Windy': 'Ventoso'
    };

    static translateWeather(condition) {
        return this.WEATHER_TRANSLATIONS[condition] || condition;
    }
    static showTab(tabName) {
        // Ocultar todas las pestañas
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.remove('active');
        });

        // Ocultar todos los botones activos
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });

        // Mostrar pestaña seleccionada
        const tab = document.getElementById(tabName);
        if (tab) {
            tab.classList.add('active');
        }

        // Marcar botón activo
        document.querySelector(`[data-tab="${tabName}"]`)?.classList.add('active');

        // Scroll al inicio
        document.querySelector('.main-content').scrollTop = 0;
    }

    static renderGarment(garment) {
        return `
            <div class="item-card" data-id="${garment.id}">
                <img src="/uploads/${garment.filename}" alt="${garment.type}" class="item-image">
                <div class="item-info">
                    <div class="item-type">${garment.type}</div>
                    <div class="item-details">
                        ${garment.color} • ${garment.style}
                    </div>
                    <div class="item-reason">
                        ${garment.season}
                    </div>
                </div>
            </div>
        `;
    }

    static renderOutfitItem(item) {
        return `
            <div class="item-card">
                <img src="/uploads/${item.garment.filename}" alt="${item.garment.type}" class="item-image">
                <div class="item-info">
                    <div class="item-type">${item.garment.type}</div>
                    <div class="item-details">
                        ${item.garment.color}
                    </div>
                    <div class="item-reason">${item.reason}</div>
                </div>
            </div>
        `;
    }

    static renderHistoryItem(outfit) {
        const date = DateUtils.formatDate(outfit.date);
        const feedback = outfit.feedback !== 'pending' ? 
            `<span class="history-item-feedback">${outfit.feedback === 'like' ? '👍 Me encantó' : '👎 No me gustó'}</span>` : 
            '';
        
        // Renderizar imágenes de las prendas
        const garmentsHtml = outfit.items && outfit.items.length > 0 ?
            `<div class="history-item-garments">
                ${outfit.items.map(item => {
                    const garment = item.garment;
                    const img = garment.image_path || '';
                    return `
                        <div class="history-garment-item" title="${garment.type || 'Prenda'}: ${garment.color || ''}">
                            <img src="${img}" alt="${garment.type || 'Prenda'}" loading="lazy" onerror="this.src='/static/images/placeholder.png'">
                            <span class="garment-label">${garment.color || ''}</span>
                        </div>
                    `;
                }).join('')}
            </div>` : '';
        
        return `
            <div class="history-item">
                <div class="history-item-date">${date}</div>
                <div class="history-item-weather">
                    🌡️ ${Math.round(outfit.weather.temperature || 20)}°C • ${UIManager.translateWeather(outfit.weather.condition)}
                </div>
                <div class="history-item-score">
                    ⭐ Score: ${Math.round(outfit.score)}%
                </div>
                ${garmentsHtml}
                ${feedback}
            </div>
        `;
    }

    static updateScoreBar(score) {
        const bar = document.getElementById('scoreBar');
        const value = document.getElementById('scoreValue');
        if (bar && value) {
            bar.style.width = `${score}%`;
            value.textContent = `${Math.round(score)}%`;
        }
    }

    static setLoading(elementId, loading) {
        const element = document.getElementById(elementId);
        if (element) {
            element.style.opacity = loading ? '0.6' : '1';
            element.style.pointerEvents = loading ? 'none' : 'auto';
        }
    }

    static showWeather(weatherInfo) {
        const title = document.getElementById('weatherTitle');
        const desc = document.getElementById('weatherDesc');
        
        if (title && desc) {
            const temp = weatherInfo.temperature || 20;
            const humidity = weatherInfo.humidity || 50;
            const wind = weatherInfo.wind_speed || 0;
            const condition = weatherInfo.condition || 'Unknown';
            const translatedCondition = this.translateWeather(condition);
            
            title.textContent = `${translatedCondition} • ${Math.round(temp)}°C`;
            desc.textContent = `Humedad: ${Math.round(humidity)}% | Viento: ${wind.toFixed(1)} m/s`;
        }
    }

    static showOutfitItems(items) {
        const container = document.getElementById('outfitItems');
        if (container) {
            container.innerHTML = items.map(item => UIManager.renderOutfitItem(item)).join('');
        }
    }

    static showExplanation(explanation) {
        const elem = document.getElementById('explanation');
        if (elem) {
            elem.textContent = explanation;
        }
    }
}

class ImageUploadManager {
    static setupUploadArea(uploadAreaId, inputId) {
        const uploadArea = document.getElementById(uploadAreaId);
        const imageInput = document.getElementById(inputId);

        if (!uploadArea || !imageInput) return;

        // Click para seleccionar
        uploadArea.addEventListener('click', () => imageInput.click());

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragging');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragging');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragging');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                imageInput.files = files;
                imageInput.dispatchEvent(new Event('change', { bubbles: true }));
            }
        });
    }

    static async handleFileSelect(event, callback) {
        const file = event.target.files[0];
        if (!file) return;

        if (!await FileManager.isImageFile(file)) {
            NotificationManager.show('Por favor selecciona una imagen válida', 'error');
            return;
        }

        if (callback) {
            callback(file);
        }
    }
}
