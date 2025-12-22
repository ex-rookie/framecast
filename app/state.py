import os
from .config import Config

class AppState:
    def __init__(self):
        # Initialize active folder
        initial_path = os.path.join(Config.IMAGE_FOLDER, Config.STARTUP_SUBFOLDER)
        if not os.path.exists(initial_path):
            initial_path = Config.IMAGE_FOLDER
        self.current_active_folder = initial_path
        
        # Weather cache
        self.weather_cache = {"data": None, "last_fetched": 0}

# Global state instance
app_state = AppState()