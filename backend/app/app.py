from flask import Flask
from flask_restful import Api
from flask_cors import CORS

def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Enable CORS for all routes
    CORS(app)

    # Initialize the API
    api = Api(app)

    # Register blueprints
    from app.api.auth import auth_bp
    from app.api.files import files_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(files_bp, url_prefix='/files')

    @app.route('/')
    def health_check():
        return {'status': 'ok', 'message': 'LegalEase API is running'}

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
