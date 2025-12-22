#!/usr/bin/env python3
"""
FrameCast - Chromecast Photo Slideshow
Entry point for the application.
"""

from app import create_app
from app.config import Config

if __name__ == "__main__":
    app = create_app()
    app.run(host='0.0.0.0', port=Config.PORT, debug=False, use_reloader=False)