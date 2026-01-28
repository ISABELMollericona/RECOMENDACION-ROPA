import os
import jwt
from functools import wraps
from flask import request, jsonify, current_app
from datetime import datetime, timedelta


def create_token(user_id):
    exp_seconds = int(os.getenv('JWT_EXP_DELTA_SECONDS', '86400'))
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(seconds=int(exp_seconds))
    }
    token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    return token


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth = request.headers.get('Authorization')
            parts = auth.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = data['user_id']
        except Exception as e:
            return jsonify({'message': 'Token is invalid', 'error': str(e)}), 401
        return f(user_id=user_id, *args, **kwargs)

    return decorated
