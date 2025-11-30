# app/__init__.py

from flask import Flask
from flask_cors import CORS
from app.routes import api

def create_app():
    app = Flask(__name__)
    CORS(app)  # Enable CORS so React frontend can access backend

    # Config (you can also import from config.py)
    app.config['DEBUG'] = True

    # Register blueprints
    app.register_blueprint(api, url_prefix='/api')

    return app
