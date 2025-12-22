import os
import time
import socket
import urllib.parse
import urllib.request
import json
import datetime
import random
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
from .config import Config
from .state import app_state

def get_local_ip():
    """Get the local IP address of the machine."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def get_real_weather():
    """Fetch weather data from OpenWeatherMap API with caching."""
    now = time.time()
    cache = app_state.weather_cache
    
    if cache["data"] and (now - cache["last_fetched"] < Config.WEATHER_CACHE_DURATION):
        return cache["data"]
    
    if not Config.OWM_API_KEY or not Config.LAT or not Config.LON:
        return {"temp": "--", "condition": "Cloud", "description": ""}
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={Config.LAT}&lon={Config.LON}&appid={Config.OWM_API_KEY}&units=metric"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
            result = {
                "temp": str(round(data["main"]["temp"])),
                "condition": data["weather"][0]["main"],
                "description": data["weather"][0]["description"].lower()
            }
            cache["data"] = result
            cache["last_fetched"] = now
            return result
    except:
        return {"temp": "--", "condition": "Cloud", "description": ""}

def get_weather_svg(condition_text):
    """Generate SVG icon based on weather condition."""
    c = condition_text.lower()
    svg = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="filter: drop-shadow(0px 1px 2px rgba(0,0,0,0.5));">'
    
    if 'rain' in c or 'drizzle' in c:
        path = '<path d="M16 13v8M8 13v8M12 15v8M20 16.58A5 5 0 0 0 18 7h-1.26A8 8 0 1 0 4 15.25"></path>'
    elif 'storm' in c or 'thunder' in c:
        path = '<path d="M19 16.9A5 5 0 0 0 18 7h-1.26a8 8 0 1 0-11.62 9"></path><polyline points="13 11 9 17 15 17 11 23"></polyline>'
    elif 'snow' in c:
        path = '<line x1="12" y1="2" x2="12" y2="22"></line><line x1="12" y1="8" x2="8" y2="6"></line><line x1="12" y1="8" x2="16" y2="6"></line><line x1="2" y1="12" x2="22" y2="12"></line>'
    elif 'cloud' in c or 'overcast' in c:
        path = '<path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"></path>'
    elif 'clear' in c or 'sunny' in c:
        path = '<circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>'
    else:
        path = '<path d="M17 18a5 5 0 0 0-1.68-9.54 8.59 8.59 0 0 0-1.58-6.13 9 9 0 0 0-13.38 6.94 4 4 0 0 0 1.27 7.73"></path>'
    
    return f'{svg}{path}</svg>'

def get_date_taken(path):
    """Extract date taken from image EXIF data or file modification time."""
    try:
        with Image.open(path) as img:
            exif = img._getexif()
            if exif:
                date_str = exif.get(36867)
                if date_str:
                    return datetime.datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S").strftime("%d %b %y")
    except:
        pass
    return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d %b %y")

def get_images_metadata(scan_path):
    """Scan directory for images and return metadata."""
    data = []
    print(f"Scanning {scan_path}...")
    
    for current_root, dirs, files in os.walk(scan_path):
        dirs[:] = [d for d in dirs if d not in Config.EXCLUDED_DIRS]
        for file in files:
            if file.lower().endswith(Config.VALID_IMG_EXT):
                full_path = os.path.join(current_root, file)
                rel_from_root = os.path.relpath(full_path, Config.IMAGE_FOLDER).replace("\\", "/")
                data.append({
                    "url": f"/images/{urllib.parse.quote(rel_from_root)}",
                    "date": get_date_taken(full_path),
                    "desc": os.path.splitext(file)[0].replace("_", " ").title()
                })
    
    # Sort images based on configuration
    if Config.CHRONOLOGICAL:
        try:
            data.sort(key=lambda x: datetime.datetime.strptime(x['date'], "%d %b %y"))
        except:
            pass
    else:
        random.shuffle(data)
    
    return data

def process_image(path):
    """Process image with background blur and proper scaling."""
    import io
    from flask import send_file
    
    try:
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Create foreground image
            fg_img = img.copy()
            fg_img.thumbnail(Config.MAX_RESOLUTION, Image.Resampling.LANCZOS)
            
            # Create background image
            bg_img = img.copy()
            aspect = bg_img.width / bg_img.height
            target = Config.MAX_RESOLUTION[0] / Config.MAX_RESOLUTION[1]
            
            if aspect > target:
                new_h = Config.MAX_RESOLUTION[1]
                new_w = int(new_h * aspect)
            else:
                new_w = Config.MAX_RESOLUTION[0]
                new_h = int(new_w / aspect)
            
            bg_img = bg_img.resize((new_w, new_h), Image.Resampling.BILINEAR)
            left = (bg_img.width - Config.MAX_RESOLUTION[0]) / 2
            top = (bg_img.height - Config.MAX_RESOLUTION[1]) / 2
            bg_img = bg_img.crop((left, top, left + Config.MAX_RESOLUTION[0], top + Config.MAX_RESOLUTION[1]))
            bg_img = bg_img.filter(ImageFilter.GaussianBlur(radius=30))
            bg_img = ImageEnhance.Brightness(bg_img).enhance(0.5)
            
            # Composite images
            fg_x = (Config.MAX_RESOLUTION[0] - fg_img.width) // 2
            fg_y = (Config.MAX_RESOLUTION[1] - fg_img.height) // 2
            bg_img.paste(fg_img, (fg_x, fg_y))
            
            # Return processed image
            img_io = io.BytesIO()
            bg_img.save(img_io, 'JPEG', quality=85)
            img_io.seek(0)
            return send_file(img_io, mimetype='image/jpeg')
    except:
        return None