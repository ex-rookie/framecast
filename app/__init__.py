import pillow_heif
from flask import Flask
from .config import Config
from .routes import bp
from .services import chromecast_service

# Register HEIF support
pillow_heif.register_heif_opener()

def create_app():
    """Flask application factory."""
    app = Flask(__name__)
    
    # Register blueprints
    app.register_blueprint(bp)
    
    # Start Chromecast watchdog service
    chromecast_service.start_watchdog()
    
    return app