"""
Aplicación principal Flask para PWA Outfit Recommender
"""
import os
from datetime import datetime, date
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS  # type: ignore
from werkzeug.utils import secure_filename
from pathlib import Path

# Importar modelos y utilidades
from models.database import db, Garment, Outfit, OutfitItem, WeatherHistory, StatisticsModel
from utils.weather_service import WeatherService
from utils.image_processor import ImageProcessor
from utils.outfit_generator import OutfitGenerator
from ai_models.classifier import GarmentClassifier
from config import config

# Constantes
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

# Logger
import logging
from traceback import format_exc
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def _is_allowed_file(filename: str | None, allowed_extensions: set) -> bool:
    """Valida extensión de archivo"""
    if filename is None:
        return False
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def create_app(config_name='development'):
    """
    Factory function para crear la aplicación Flask
    
    Args:
        config_name (str): Configuración a usar
        
    Returns:
        Flask: Aplicación configurada
    """
    app = Flask(__name__, 
                template_folder='../pwa_frontend',
                static_folder='../pwa_frontend',
                static_url_path='')
    
    # Configurar
    app.config.from_object(config.get(config_name, config['development']))
    
    # Crear carpeta de uploads
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Inicializar extensiones
    db.init_app(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Crear tablas
    with app.app_context():
        db.create_all()
        
        # Crear estadísticas si no existen
        if StatisticsModel.query.first() is None:
            stats = StatisticsModel()
            db.session.add(stats)
            db.session.commit()
    
    # Inicializar clasificador
    classifier = GarmentClassifier()
    
    # ==================== RUTAS PWA ====================
    
    @app.route('/')
    @app.route('/index.html')
    def index():
        """Sirve la página principal del PWA"""
        return send_from_directory('../pwa_frontend', 'index.html')
    
    @app.route('/manifest.json')
    def manifest():
        """Sirve el manifest del PWA"""
        return send_from_directory('../pwa_frontend', 'manifest.json')
    
    @app.route('/sw.js')
    def service_worker():
        """Sirve el Service Worker"""
        return send_from_directory('../pwa_frontend/js', 'service-worker.js'), 200, {'Content-Type': 'application/javascript'}
    
    # ==================== RUTAS DE PRENDAS ====================
    
    @app.route('/api/garments', methods=['POST'])
    def upload_garment():
        """
        Sube una nueva prenda
        
        Request:
            - image: archivo de imagen
            - type: tipo de prenda (opcional, clasificado automáticamente)
        
        Returns:
            JSON con prenda creada
        """
        try:
            if 'image' not in request.files:
                return jsonify({'error': 'No image provided'}), 400
            
            file = request.files['image']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Validar tipo de archivo
            if not _is_allowed_file(file.filename, ALLOWED_EXTENSIONS):
                return jsonify({'error': 'File type not allowed'}), 400
            
            # Guardar archivo
            filename = secure_filename(f"{datetime.utcnow().timestamp()}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Ruta relativa para el navegador (se servirá por /uploads/filename)
            web_image_path = f"/uploads/{filename}"
            
            # Extraer color
            color_info = ImageProcessor.extract_dominant_color(filepath)
            
            # Clasificar prenda
            classification = classifier.classify(filepath, color_info)
            
            # Guardar en BD
            garment: Garment = Garment(  # type: ignore
                filename=filename,  # type: ignore
                image_path=web_image_path,  # type: ignore
                garment_type=classification.get('garment_type', 'desconocido'),  # type: ignore
                color=classification.get('color', 'desconocido'),  # type: ignore
                style=classification.get('style', 'casual'),  # type: ignore
                season=classification.get('season', 'all-season'),  # type: ignore
                ai_confidence=classification.get('confidence', 0.5)  # type: ignore
            )
            db.session.add(garment)
            
            # Actualizar estadísticas
            stats = StatisticsModel.query.first()
            if stats:
                stats.total_garments += 1
                db.session.add(stats)
            
            db.session.commit()
            
            logger.info(f'Garment uploaded: {filename}')
            
            return jsonify({
                'success': True,
                'garment': garment.to_dict()
            }), 201
            
        except Exception as e:
            logger.error(f'Error uploading garment: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/garments', methods=['GET'])
    def list_garments():
        """Lista todas las prendas guardadas"""
        try:
            garments = Garment.query.all()
            return jsonify({
                'success': True,
                'count': len(garments),
                'garments': [g.to_dict() for g in garments]
            }), 200
        except Exception as e:
            logger.error(f'Error listing garments: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/garments/<int:garment_id>', methods=['GET'])
    def get_garment(garment_id):
        """Obtiene una prenda específica"""
        try:
            garment = Garment.query.get(garment_id)
            if not garment:
                details = {'message': 'Garment not found', 'garment_id': garment_id}
                logger.warning(f'Garment not found: {details}')
                return jsonify({'success': False, 'status_code': 404, 'error': 'Garment not found', 'details': details}), 404
            
            return jsonify({
                'success': True,
                'garment': garment.to_dict()
            }), 200
        except Exception as e:
            logger.error(f'Error getting garment: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/garments/<int:garment_id>', methods=['DELETE'])
    def delete_garment(garment_id):
        """Elimina una prenda"""
        try:
            garment = Garment.query.get(garment_id)
            if not garment:
                details = {'message': 'Garment not found', 'garment_id': garment_id}
                logger.warning(f'Garment not found (delete): {details}')
                return jsonify({'success': False, 'status_code': 404, 'error': 'Garment not found', 'details': details}), 404
            
            # Eliminar archivo
            if os.path.exists(garment.image_path):
                os.remove(garment.image_path)
            
            # Eliminar de BD
            db.session.delete(garment)
            db.session.commit()
            
            logger.info(f'Garment deleted: {garment_id}')
            
            return jsonify({'success': True, 'message': 'Garment deleted'}), 200
        except Exception as e:
            logger.error(f'Error deleting garment: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    # ==================== RUTAS DE OUTFITS ====================
    
    @app.route('/api/outfits/generate', methods=['POST'])
    def generate_outfit():
        """
        Genera un outfit basado en ubicación y clima
        
        Request JSON:
            - latitude: float
            - longitude: float
        
        Returns:
            JSON con outfit recomendado
        """
        try:
            data = request.get_json() or {}
            lat = data.get('latitude')
            lon = data.get('longitude')
            
            if lat is None or lon is None:
                return jsonify({'error': 'Location required'}), 400
            
            # Verificar que hay prendas
            garment_count = Garment.query.count()
            if garment_count < 3:
                logger.warning(f'Insufficient garments: {garment_count}')
                return jsonify({
                    'success': False, 
                    'status_code': 400, 
                    'error': 'No hay suficientes prendas. Carga al menos 3 prendas de ropa.',
                    'details': {'garment_count': garment_count}
                }), 400
            
            # Obtener clima
            weather = WeatherService.get_weather(lat, lon)
            logger.info(f'Weather obtained: {weather.get("condition")} at {weather.get("temperature")}C')
            
            # Clasificar clima correctamente
            weather_classification = WeatherService.classify_weather_condition(
                weather.get('condition', 'Mild'),
                weather.get('temperature', 20),
                weather.get('humidity', 50)
            )
            
            # Crear diccionario de clima completo para el generador
            weather_info = {
                'type': weather_classification.get('type', 'mild'),
                'temperature': weather.get('temperature', 20),
                'condition': weather.get('condition', 'Unknown'),
                'humidity': weather.get('humidity', 50),
                'description': weather.get('description', ''),
                'wind_speed': weather.get('wind_speed', 0),
            }
            
            location_info = weather.get('location', {})
            
            logger.debug(f'Generating outfit with weather: {weather_info}')
            
            # Generar outfit
            outfit_result = OutfitGenerator.generate_outfit(weather_info, location_info)
            
            if not outfit_result.get('success', False):
                reason = outfit_result.get('message', 'Unknown reason')
                details = {
                    'reason': reason,
                    'weather_type': weather_info.get('type'),
                    'garment_count': garment_count
                }
                logger.warning(f'Outfit generation failed: {details}')
                return jsonify({
                    'success': False, 
                    'status_code': 400, 
                    'error': f'No se pudo generar outfit: {reason}',
                    'details': details
                }), 400
            
            # Guardar en BD si es hoy
            today = date.today()
            existing = Outfit.query.filter_by(date=today).first()
            
            if not existing:
                outfit: Outfit = Outfit(  # type: ignore
                    date=today,  # type: ignore
                    weather_temp=weather.get('temperature', 20),  # type: ignore
                    weather_condition=weather.get('condition', 'unknown'),  # type: ignore
                    weather_humidity=weather.get('humidity', 50),  # type: ignore
                    latitude=lat,  # type: ignore
                    longitude=lon,  # type: ignore
                    location_name=weather.get('location', {}).get('name', 'Unknown'),  # type: ignore
                    outfit_score=outfit_result.get('score', 0),  # type: ignore
                    explanation=outfit_result.get('explanation', '')  # type: ignore
                )
                db.session.add(outfit)
                db.session.flush()
                
                # Agregar items
                for item_data in outfit_result.get('items', []):
                    garment_id = item_data.get('garment', {}).get('id')
                    if garment_id:
                        garment = Garment.query.get(garment_id)
                        if garment:
                            outfit_item: OutfitItem = OutfitItem(  # type: ignore
                                outfit_id=outfit.id,  # type: ignore
                                garment_id=garment.id,  # type: ignore
                                reason=item_data.get('reason', '')  # type: ignore
                            )
                            db.session.add(outfit_item)
                            garment.usage_count += 1
                            garment.last_used = datetime.utcnow()
                
                db.session.commit()
                logger.info(f'Outfit generated and saved for {today}')
            
            return jsonify({
                'success': True,
                'outfit': outfit_result
            }), 200
            
        except Exception as e:
            logger.error(f'Error generating outfit: {str(e)}', exc_info=True)
            return jsonify({
                'success': False,
                'status_code': 500,
                'error': f'Error interno: {str(e)}',
                'details': {}
            }), 500
    
    @app.route('/api/outfits/today', methods=['GET'])
    def get_today_outfit():
        """Obtiene el outfit de hoy"""
        try:
            today = date.today()
            outfit = Outfit.query.filter_by(date=today).first()
            
            if not outfit:
                logger.info(f'No outfit for today {today}')
                return jsonify({
                    'success': False, 
                    'error': 'No outfit for today'
                }), 404
            
            return jsonify({
                'success': True,
                'outfit': outfit.to_dict()
            }), 200
        except Exception as e:
            logger.error(f'Error getting today outfit: {str(e)}', exc_info=True)
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/outfits/history', methods=['GET'])
    def get_outfit_history():
        """Obtiene el historial de outfits"""
        try:
            limit = request.args.get('limit', 30, type=int)
            outfits = Outfit.query.order_by(Outfit.date.desc()).limit(limit).all()
            
            return jsonify({
                'success': True,
                'count': len(outfits),
                'outfits': [o.to_dict() for o in outfits]
            }), 200
        except Exception as e:
            logger.error(f'Error getting outfit history: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/outfits/<int:outfit_id>/feedback', methods=['POST'])
    def outfit_feedback(outfit_id):
        """
        Registra feedback sobre un outfit
        
        Request JSON:
            - feedback: 'like' o 'dislike'
        """
        try:
            outfit = Outfit.query.get(outfit_id)
            if not outfit:
                return jsonify({'error': 'Outfit not found'}), 404
            
            data = request.get_json() or {}
            feedback = data.get('feedback')
            
            if feedback not in ['like', 'dislike']:
                return jsonify({'error': 'Invalid feedback'}), 400
            
            outfit.user_feedback = feedback
            outfit.feedback_timestamp = datetime.utcnow()
            db.session.commit()
            
            logger.info(f'Feedback recorded for outfit {outfit_id}: {feedback}')
            
            return jsonify({
                'success': True,
                'message': 'Feedback recorded'
            }), 200
        except Exception as e:
            logger.error(f'Error recording feedback: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    # ==================== RUTAS DE CLIMA ====================
    
    @app.route('/api/weather', methods=['GET'])
    def get_weather():
        """Obtiene el clima actual"""
        try:
            lat = request.args.get('lat', type=float)
            lon = request.args.get('lon', type=float)
            
            if lat is None or lon is None:
                return jsonify({'error': 'Location required'}), 400
            
            weather = WeatherService.get_weather(lat, lon)
            
            # Guardar en historial
            history: WeatherHistory = WeatherHistory(  # type: ignore
                temperature=weather.get('temperature', 20),  # type: ignore
                condition=weather.get('condition', 'unknown'),  # type: ignore
                humidity=weather.get('humidity', 50),  # type: ignore
                wind_speed=weather.get('wind_speed', 0),  # type: ignore
                latitude=lat,  # type: ignore
                longitude=lon  # type: ignore
            )
            db.session.add(history)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'weather': weather
            }), 200
        except Exception as e:
            logger.error(f'Error getting weather: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    # ==================== RUTAS DE ESTADÍSTICAS ====================
    
    @app.route('/api/statistics', methods=['GET'])
    def get_statistics():
        """Obtiene estadísticas de uso"""
        try:
            stats = StatisticsModel.query.first()
            total_outfits = Outfit.query.count()
            total_garments = Garment.query.count()
            
            if stats:
                stats.total_garments = total_garments
                stats.total_outfits = total_outfits
                db.session.commit()
            
            return jsonify({
                'success': True,
                'statistics': {
                    'total_garments': total_garments,
                    'total_outfits': total_outfits,
                    'stats': stats.to_dict() if stats else {}
                }
            }), 200
        except Exception as e:
            logger.error(f'Error getting statistics: {str(e)}')
            return jsonify({'error': str(e)}), 500
    
    # ==================== RUTAS DE ARCHIVOS ESTÁTICOS ====================
    
    @app.route('/uploads/<path:filename>')
    def serve_upload(filename):
        """Sirve archivos cargados"""
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    
    @app.route('/api/outfits/generate-simple', methods=['POST'])
    def generate_outfit_simple():
        """
        Genera un outfit simple sin requerir ubicación
        Solo usando prendas disponibles
        
        Request JSON (opcional):
            - weather_type: 'mild', 'cold', 'hot', 'rainy', etc (default: 'mild')
            - temperature: número (default: 20)
        
        Returns:
            JSON con outfit recomendado
        """
        try:
            data = request.get_json() or {}
            weather_type = data.get('weather_type', 'mild')
            temperature = data.get('temperature', 20)
            
            # Crear info de clima mínima
            weather_info = {
                'type': weather_type,
                'temperature': temperature,
                'condition': weather_type.capitalize(),
                'humidity': 50,
                'description': ''
            }
            
            # Generar outfit
            outfit_result = OutfitGenerator.generate_outfit(weather_info, None)
            
            if not outfit_result.get('success', False):
                reason = outfit_result.get('message', 'Unknown reason')
                logger.info(f'Outfit generation failed: {reason}')
                return jsonify({
                    'success': False,
                    'error': 'Could not generate outfit',
                    'reason': reason
                }), 400
            
            return jsonify({
                'success': True,
                'outfit': outfit_result
            }), 200
            
        except Exception as e:
            logger.error(f'Error generating simple outfit: {str(e)}', exc_info=True)
            return jsonify({'error': str(e)}), 500
    
    # ==================== ERROR HANDLERS ====================
    
    @app.errorhandler(404)
    def not_found(error):
        details = {
            'message': getattr(error, 'description', str(error)),
            'path': request.path,
            'method': request.method
        }
        logger.warning(f'404 Not Found: {details}')
        return jsonify({'success': False, 'status_code': 404, 'error': 'Not found', 'details': details}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        tb = format_exc()
        details = {
            'message': str(error),
            'path': request.path,
            'method': request.method,
            'traceback': tb
        }
        logger.error(f'Internal error: {details}')
        db.session.rollback()
        return jsonify({'success': False, 'status_code': 500, 'error': 'Internal server error', 'details': details}), 500
    
    return app

if __name__ == '__main__':
    app = create_app('development')
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    app = create_app('development')
    app.run(host='0.0.0.0', port=5000, debug=True)
