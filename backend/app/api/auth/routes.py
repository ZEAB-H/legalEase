from flask import request, jsonify
from flask_jwt_extended import create_access_token
from . import auth_bp

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint."""
    data = request.get_json()

    # In a real application, you would verify credentials against a database
    username = data.get('username')
    password = data.get('password')

    # Dummy authentication - replace with real authentication logic
    if username and password:
        access_token = create_access_token(identity=username)
        return jsonify({
            'access_token': access_token,
            'message': 'Login successful'
        }), 200

    return jsonify({'message': 'Invalid credentials'}), 401

@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    """Token refresh endpoint."""
    # In a real application, you would implement token refresh logic
    return jsonify({'message': 'Token refresh endpoint'}), 200
