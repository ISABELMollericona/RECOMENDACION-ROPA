import os
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import db, User, Garment, Outfit, OutfitItem, Feedback
from auth import create_token, token_required
from utils import get_weather
from classifier import classify_image, detect_body_type
from dataset_loader import get_outfit_combinations, select_user_garments
from datetime import datetime


def create_app():
    app = Flask(__name__, 
                template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
                static_folder=os.path.join(os.path.dirname(__file__), 'static'))
    # Load env vars
    from dotenv import load_dotenv
    load_dotenv()

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_secret')
    db_url = os.getenv('DATABASE_URL')
    if db_url:
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    # Crear tablas al iniciar la aplicación (Flask 3.x removed before_first_request)
    with app.app_context():
        db.create_all()

    # PWA Routes
    @app.route('/')
    def index():
        """Servir la aplicación web principal"""
        from flask import render_template
        return render_template('index.html')

    @app.route('/api/register', methods=['POST'])
    def register():
        data = request.json or {}
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        if not username or not email or not password:
            return jsonify({'message': 'Missing fields'}), 400
        if User.query.filter((User.username == username) | (User.email == email)).first():
            return jsonify({'message': 'User exists'}), 400
        user = User(username=username, email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        token = create_token(user.id)
        return jsonify({'token': token})

    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.json or {}
        username = data.get('username')
        password = data.get('password')
        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'message': 'Invalid credentials'}), 401
        token = create_token(user.id)
        return jsonify({'token': token})

    @app.route('/api/prenda', methods=['POST'])
    @token_required
    def upload_garment(user_id):
        if 'image' not in request.files:
            return jsonify({'message': 'Image required'}), 400
        image = request.files['image']
        filename = secure_filename(image.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(save_path)
        # Intentar segmentar la prenda y guardar versión segmentada
        try:
            # Import lazy para no requerir OpenCV al arrancar el servidor
            from segmentation import segment_clothes
            try:
                segmented_path = segment_clothes(save_path)
                # opcional: reassign save_path to segmented image for classification
                save_path = segmented_path
            except Exception as e:
                print(f"Segmentation failed during processing: {e}")
        except Exception:
            # Modulo de segmentación no disponible (cv2 no instalado), seguir sin segmentar
            print("Segmentation module not available; skipping segmentation")
        # classify
        tags = classify_image(save_path)
        garment = Garment(user_id=user_id, filename=filename, type=tags['type'], color=tags['color'], style=tags['style'], season=tags['season'])
        db.session.add(garment)
        db.session.commit()
        return jsonify({'id': garment.id, 'tags': tags})

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.route('/api/prendas', methods=['GET'])
    @token_required
    def list_garments(user_id):
        garments = Garment.query.filter_by(user_id=user_id).all()
        out = []
        for g in garments:
            out.append({'id': g.id, 'filename': g.filename, 'type': g.type, 'color': g.color, 'style': g.style, 'season': g.season})
        return jsonify(out)

    @app.route('/api/outfit/hoy', methods=['GET', 'POST'])
    @token_required
    def outfit_today(user_id):
        lat = request.args.get('lat') or (request.json or {}).get('lat')
        lon = request.args.get('lon') or (request.json or {}).get('lon')
        photos = (request.json or {}).get('photos', [])  # Lista de rutas locales de fotos
        
        if not lat or not lon:
            return jsonify({'message': 'lat and lon required'}), 400
        
        # Verificar si ya existe outfit para hoy
        from datetime import date as date_class
        today = str(date_class.today())
        existing_outfit = Outfit.query.filter_by(user_id=user_id).filter(db.func.date(Outfit.created_at) == today).first()
        
        if existing_outfit:
            # Devolver outfit del día (ya existe)
            items = OutfitItem.query.filter_by(outfit_id=existing_outfit.id).all()
            response = {
                'outfit_id': existing_outfit.id,
                'items': [{'id': oi.garment.id, 'type': oi.garment.type, 'filename': oi.garment.filename, 
                          'url': f'/uploads/{oi.garment.filename}'} for oi in items]
            }
            return jsonify(response)
        
        # Generar nuevo outfit para hoy
        weather = get_weather(lat, lon)
        temp = weather['temp']
        condition = weather['condition'].lower()

        # Mapear temperatura a categoría de clima
        if temp <= 12:
            weather_category = 'cold'
        elif temp >= 28:
            weather_category = 'hot'
        elif 'rain' in condition or 'lluv' in condition:
            weather_category = 'rainy'
        else:
            weather_category = 'mild'

        # Usar dataset para generar combinación
        outfit_suggestion = get_outfit_combinations(weather=weather_category)

        garments = Garment.query.filter_by(user_id=user_id).all()
        # Convertir a lista de dicts simples para la selección
        user_garments = [{'id': g.id, 'filename': g.filename, 'type': (g.type or ''), 'color': (g.color or '')} for g in garments]

        # Seleccionar prendas usando la lógica de dataset_loader
        selected_dicts = select_user_garments(user_garments, body_type=None, weather=weather_category, max_items=5)
        # Map back to ORM objects by id
        selected = []
        if selected_dicts:
            ids = [d.get('id') for d in selected_dicts if d.get('id')]
            selected = [g for g in garments if g.id in ids]
        else:
            selected = garments[:4] if garments else []

        outfit = Outfit(user_id=user_id)
        db.session.add(outfit)
        db.session.commit()
        
        for g in selected:
            oi = OutfitItem(outfit_id=outfit.id, garment_id=g.id)
            db.session.add(oi)
        db.session.commit()

        response = {
            'outfit_id': outfit.id,
            'weather': weather,
            'items': [{'id': g.id, 'type': g.type, 'filename': g.filename, 'url': f'/uploads/{g.filename}'} for g in selected]
        }
        return jsonify(response)

    @app.route('/api/body_type', methods=['POST'])
    @token_required
    def body_type(user_id):
        if 'image' not in request.files:
            return jsonify({'message': 'Image required'}), 400
        image = request.files['image']
        filename = secure_filename(image.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(save_path)
        bt = detect_body_type(save_path)
        return jsonify({'body_type': bt})

    @app.route('/api/analyze', methods=['POST'])
    def analyze_image():
        """Endpoint público para analizar imágenes sin requerir autenticación"""
        if 'image' not in request.files:
            return jsonify({'error': 'Image required'}), 400
        
        image = request.files['image']
        if image.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        filename = secure_filename(image.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(save_path)
        
        try:
            # Detectar tipo de cuerpo
            body_type = detect_body_type(save_path)
            
            # Generar recomendaciones basadas en tipo de cuerpo
            mapping = {
                'alto_delgado': ['abrigo', 'camisa', 'pantalon', 'zapatos'],
                'rectangular': ['chaqueta', 'camisa', 'pantalon', 'falda'],
                'reloj_arena': ['vestido', 'falda', 'camisa'],
                'bajo_ancho': ['pantalon', 'camisa', 'chaqueta']
            }
            
            preferred_types = mapping.get(body_type, ['camisa', 'pantalon', 'abrigo', 'zapatos'])
            
            recommendations = [
                {'style': ptype, 'description': f'Recomendamos {ptype} para tu tipo de cuerpo', 'confidence': 0.85}
                for ptype in preferred_types
            ]
            
            return jsonify({
                'body_type': body_type,
                'body_type_confidence': 0.9,
                'recommendations': recommendations
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500


    @app.route('/api/recommendations', methods=['GET'])
    @token_required
    def recommendations(user_id):
        # Devuelve prendas recomendadas según tipo de cuerpo (heurística simple)
        body_type = request.args.get('body_type')
        garments = Garment.query.filter_by(user_id=user_id).all()
        # reglas simples: mapeo body_type -> preferred garment types
        mapping = {
            'alto_delgado': ['abrigo', 'camisa', 'pantalon', 'zapatos'],
            'rectangular': ['chaqueta', 'camisa', 'pantalon', 'falda'],
            'reloj_arena': ['vestido', 'falda', 'camisa'],
            'bajo_ancho': ['pantalon', 'camisa', 'chaqueta']
        }
        preferred = mapping.get(body_type, ['camisa', 'pantalon', 'abrigo', 'zapatos'])
        selected = [g for g in garments if g.type in preferred]
        # fallback
        if not selected:
            selected = garments[:4]
        return jsonify({'body_type': body_type, 'items': [{'id': g.id, 'type': g.type, 'filename': g.filename, 'url': f'/uploads/{g.filename}'} for g in selected]})

    @app.route('/api/outfit/feedback', methods=['POST'])
    @token_required
    def outfit_feedback(user_id):
        data = request.json or {}
        outfit_id = data.get('outfit_id')
        accepted = data.get('accepted')
        note = data.get('note')
        if outfit_id is None or accepted is None:
            return jsonify({'message': 'Missing fields'}), 400
        fb = Feedback(outfit_id=outfit_id, user_id=user_id, accepted=bool(accepted), note=note)
        db.session.add(fb)
        db.session.commit()
        return jsonify({'message': 'feedback saved'})

    return app
