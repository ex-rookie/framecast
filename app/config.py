import os

class Config:
    # Chromecast Settings
    CHROMECAST_NAME = os.getenv('CHROMECAST_NAME', 'Living Room TV')
    
    # Image Settings
    IMAGE_FOLDER = os.getenv('IMAGE_FOLDER', '/app/images')
    STARTUP_SUBFOLDER = os.getenv('STARTUP_SUBFOLDER', '')
    
    # Weather Settings
    OWM_API_KEY = os.getenv('OWM_API_KEY', '')
    LAT = os.getenv('LAT', '')
    LON = os.getenv('LON', '')
    
    # Display Settings
    SHOW_OVERLAY = os.getenv('SHOW_OVERLAY', 'True').lower() == 'true'
    CHRONOLOGICAL = os.getenv('CHRONOLOGICAL', 'False').lower() == 'true'
    
    # Server Settings
    PORT = int(os.getenv('PORT', '8215'))
    
    # Constants
    TRANSITION_TIME = int(os.getenv('TRANSITION_TIME', '30000'))
    MAX_RESOLUTION = (1920, 1080)
    VALID_IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.heic', '.heif')
    WEATHER_CACHE_DURATION = 900  # 15 minutes
    EXCLUDED_DIRS = ['@eaDir', '#recycle']