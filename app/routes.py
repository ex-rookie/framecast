import os
import urllib.parse
from flask import Blueprint, jsonify, request, redirect
from .config import Config
from .state import app_state
from .utils import get_real_weather, get_weather_svg, get_images_metadata, process_image
from .ui import get_slideshow_html, get_remote_html
from .services import chromecast_service

# Create Blueprint
bp = Blueprint('main', __name__)

@bp.route('/')
def slideshow():
    """Main slideshow page."""
    return get_slideshow_html()

@bp.route('/api/weather')
def api_weather():
    """Weather API endpoint."""
    w = get_real_weather()
    return jsonify({
        "temp": w['temp'],
        "svg": get_weather_svg(w['condition']),
        "desc": w['description']
    })

@bp.route('/api/images')
def api_images():
    """Images API endpoint."""
    data = get_images_metadata(app_state.current_active_folder)
    return jsonify(data)

@bp.route('/images/<path:filename>')
def serve_image(filename):
    """Serve processed images."""
    filename = urllib.parse.unquote(filename)
    path = os.path.join(Config.IMAGE_FOLDER, filename)
    
    if not os.path.exists(path):
        return "Not found", 404
    
    processed_image = process_image(path)
    if processed_image:
        return processed_image
    else:
        return "Error processing image", 500

@bp.route('/remote')
def remote():
    """Remote control interface."""
    rel_path = request.args.get('path', '')
    if '..' in rel_path:
        rel_path = ''
    
    full_browse_path = os.path.join(Config.IMAGE_FOLDER, rel_path)
    
    dirs = []
    try:
        items = os.listdir(full_browse_path)
        items.sort()
        for item in items:
            if item in Config.EXCLUDED_DIRS:
                continue
            if os.path.isdir(os.path.join(full_browse_path, item)):
                dirs.append(item)
    except:
        pass
    
    return get_remote_html(rel_path, dirs)

@bp.route('/remote/select')
def remote_select():
    """Handle folder selection from remote."""
    album_rel = request.args.get('album', '')
    if '..' in album_rel:
        return "Invalid Path", 400
    
    new_full_path = os.path.join(Config.IMAGE_FOLDER, album_rel)
    if os.path.exists(new_full_path):
        app_state.current_active_folder = new_full_path
        chromecast_service.trigger_reload()
        return redirect(f'/remote?path={urllib.parse.quote(album_rel)}')
    else:
        return "Folder not found", 404

@bp.after_request
def add_cors(response):
    """Add CORS headers to all responses."""
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response