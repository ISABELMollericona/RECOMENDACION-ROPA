/**
 * API Cliente para comunicación con backend
 */

class APIClient {
    constructor(baseUrl = '') {
        this.baseUrl = baseUrl || '';
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}/api${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            // Manejar 404 especialmente para /outfits/today
            if (response.status === 404 && endpoint.includes('/outfits/today')) {
                // Es normal no tener outfit para hoy - retornar sin error
                try {
                    const data = await response.json();
                    return { 
                        success: false, 
                        status_code: 404, 
                        error: data.error || 'No outfit for today',
                        ...data 
                    };
                } catch (e) {
                    return { 
                        success: false, 
                        status_code: 404, 
                        error: 'No outfit for today'
                    };
                }
            }
            
            if (!response.ok) {
                let errorData;
                try {
                    errorData = await response.json();
                } catch (e) {
                    errorData = { error: response.statusText };
                }
                const errorMsg = errorData.error || `HTTP ${response.status}`;
                console.error('API Error:', errorMsg);
                throw new Error(errorMsg);
            }

            return await response.json();
        } catch (error) {
            // No re-loguear si ya fue loguado
            if (!error.message.includes('API Error')) {
                console.error('API Error:', error.message);
            }
            throw error;
        }
    }

    // ==================== PRENDAS ====================

    async uploadGarment(file) {
        const formData = new FormData();
        formData.append('image', file);

        const url = `${this.baseUrl}/api/garments`;
        const response = await fetch(url, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Error uploading garment');
        }

        return await response.json();
    }

    async listGarments() {
        return this.request('/garments', { method: 'GET' });
    }

    async getGarment(id) {
        return this.request(`/garments/${id}`, { method: 'GET' });
    }

    async deleteGarment(id) {
        return this.request(`/garments/${id}`, { method: 'DELETE' });
    }

    // ==================== OUTFITS ====================

    async generateOutfit(latitude, longitude) {
        return this.request('/outfits/generate', {
            method: 'POST',
            body: JSON.stringify({ latitude, longitude })
        });
    }

    async getTodayOutfit() {
        try {
            return await this.request('/outfits/today', { method: 'GET' });
        } catch (error) {
            // 404 es esperado cuando no hay outfit - retornar respuesta normal
            if (error.message.includes('404')) {
                return { 
                    success: false, 
                    status_code: 404, 
                    error: 'No outfit for today' 
                };
            }
            throw error;
        }
    }

    async getOutfitHistory(limit = 30) {
        return this.request(`/outfits/history?limit=${limit}`, { method: 'GET' });
    }

    async outfitFeedback(outfitId, feedback) {
        return this.request(`/outfits/${outfitId}/feedback`, {
            method: 'POST',
            body: JSON.stringify({ feedback })
        });
    }

    // ==================== CLIMA ====================

    async getWeather(latitude, longitude) {
        return this.request(`/weather?lat=${latitude}&lon=${longitude}`, { method: 'GET' });
    }

    // ==================== ESTADÍSTICAS ====================

    async getStatistics() {
        return this.request('/statistics', { method: 'GET' });
    }
}

const api = new APIClient();
