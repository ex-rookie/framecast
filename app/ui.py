import os
from .config import Config
from .utils import get_real_weather, get_weather_svg

def get_slideshow_html():
    """Generate the main slideshow HTML page."""
    w = get_real_weather()
    overlay_style = "" if Config.SHOW_OVERLAY else ".ui, .scrim { display: none !important; }"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500&display=swap');
            body, html {{ margin: 0; background: #000; height: 100%; overflow: hidden; font-family: 'Roboto', sans-serif; color: #fff; }}
            
            .slide {{ 
                position: absolute; top: 0; left: 0; width: 100%; height: 100%; 
                background-position: center; 
                background-size: contain; 
                background-repeat: no-repeat; 
                opacity: 0; 
                transition: opacity 3s ease-in-out; 
                z-index: 0;
                animation: kenBurns 45s ease-in-out infinite;
            }}
            .slide.active {{ opacity: 1; }}
            
            /* Vignette overlay */
            .slide::after {{
                content: '';
                position: absolute;
                top: 0; left: 0; right: 0; bottom: 0;
                background: radial-gradient(circle, transparent 50%, rgba(0,0,0,0.4) 100%);
                pointer-events: none;
                z-index: 1;
            }}
            
            /* Ken Burns cinematic effect */
            @keyframes kenBurns {{
                0% {{ transform: scale(1.0) translateX(0%) translateY(0%); }}
                25% {{ transform: scale(1.08) translateX(-2%) translateY(-1%); }}
                50% {{ transform: scale(1.12) translateX(1%) translateY(-2%); }}
                75% {{ transform: scale(1.06) translateX(-1%) translateY(1%); }}
                100% {{ transform: scale(1.0) translateX(0%) translateY(0%); }}
            }}
            
            .scrim {{ position: absolute; bottom: 0; left: 0; width: 100%; height: 40%; background: linear-gradient(to top, rgba(0,0,0,0.85) 0%, transparent 100%); z-index: 1; }}
            .ui {{ position: absolute; bottom: 45px; left: 60px; right: 60px; display: flex; justify-content: space-between; align-items: flex-end; z-index: 2; text-shadow: 0 2px 4px rgba(0,0,0,0.5); }}
            .info-left {{ display: flex; flex-direction: column; align-items: flex-start; max-width: 55%; }}
            .desc-box {{ font-size: 22px; font-weight: 400; opacity: 0.95; margin-bottom: 4px; transition: opacity 1.5s ease-in-out; }}
            .date-taken {{ font-size: 14px; font-weight: 300; opacity: 0.7; letter-spacing: 0.5px; transition: opacity 1.5s ease-in-out; }}
            .info-right {{ display: flex; flex-direction: row; align-items: flex-end; gap: 25px; text-align: right; }}
            .sub-text {{ font-size: 18px; font-weight: 300; opacity: 0.8; margin-top: 2px; }}
            .weather-group {{ display: flex; flex-direction: column; align-items: flex-end; }}
            .weather-main {{ display: flex; align-items: center; gap: 8px; font-size: 32px; font-weight: 300; opacity: 0.9; margin-bottom: 2px; }}
            .time-group {{ display: flex; flex-direction: column; align-items: flex-end; }}
            .clock {{ font-size: 56px; font-weight: 300; line-height: 0.9; letter-spacing: -1px; margin-bottom: 2px; opacity: 0.7; }}
            {overlay_style}
        </style>
    </head>
    <body>
        <div id="slide1" class="slide active"></div>
        <div id="slide2" class="slide"></div>
        <div class="scrim"></div>
        <div class="ui">
            <div class="info-left">
                <div class="desc-box" id="img-desc">Coming up...</div>
                <div class="date-taken" style="display: none;">Taken: <span id="date-taken">--</span></div>
            </div>
            <div class="info-right">
                <div class="weather-group">
                    <div class="weather-main">
                        <span id="temp-val">{w['temp']}°</span>
                        <span id="weather-icon">{get_weather_svg(w['condition'])}</span>
                    </div>
                    <div class="sub-text" id="weather-desc">{w['description']}</div>
                </div>
                <div class="time-group">
                    <div class="clock" id="clock">--:--</div>
                    <div class="sub-text" id="date-today">--</div>
                </div>
            </div>
        </div>
        <script>
            let slides = [];
            let idx = 0;
            let active = document.getElementById('slide1');
            let next = document.getElementById('slide2');
            let dateTakenEl = document.getElementById('date-taken');
            let descEl = document.getElementById('img-desc');
            let knownUrls = new Set();
            let slideTimer = null;

            function updateTime() {{
                const now = new Date();
                const h = String(now.getHours()).padStart(2, '0');
                const m = String(now.getMinutes()).padStart(2, '0');
                document.getElementById('clock').innerText = h + ':' + m;
                const options = {{ weekday: 'short', day: '2-digit', month: 'short' }};
                document.getElementById('date-today').innerText = now.toLocaleDateString('en-GB', options); 
            }}
            setInterval(updateTime, 1000); updateTime();

            function nextSlide() {{
                if (slides.length === 0) return;
                
                idx = (idx + 1) % slides.length;
                let data = slides[idx];
                
                let img = new Image();
                img.src = data.url;
                img.onload = () => {{
                    // Start fade out closer to image change
                    setTimeout(() => {{
                        descEl.style.opacity = '0';
                        dateTakenEl.parentElement.style.opacity = '0';
                    }}, 2500); // Fade out starts much closer to image change
                    
                    // Change image and content
                    setTimeout(() => {{
                        next.style.backgroundImage = "url('" + data.url + "')";
                        next.classList.add('active');
                        active.classList.remove('active');
                        
                        dateTakenEl.innerText = data.date;
                        dateTakenEl.parentElement.style.display = 'block';
                        descEl.innerText = data.desc;
                        
                        // Fade metadata back in with new image
                        setTimeout(() => {{
                            descEl.style.opacity = '0.95';
                            dateTakenEl.parentElement.style.opacity = '0.7';
                        }}, 2000); // Fade in after image transition completes
                        
                        let temp = active; active = next; next = temp;
                    }}, 2700); // Image change at 2.7s (1.2s + 1.5s fade)
                }};
                img.onerror = () => {{ nextSlide(); }};
            }}
            
            slideTimer = setInterval(nextSlide, {Config.TRANSITION_TIME});

            function fetchContent() {{
                fetch('/api/weather').then(r=>r.json()).then(d=>{{
                    document.getElementById('temp-val').innerText = d.temp + '°';
                    document.getElementById('weather-icon').innerHTML = d.svg;
                    document.getElementById('weather-desc').innerText = d.desc;
                }});
                
                fetch('/api/images').then(r=>r.json()).then(newData => {{
                    if (newData.length > 0) {{
                        if (slides.length === 0) {{
                            slides = newData;
                            knownUrls = new Set(slides.map(s => s.url));
                            nextSlide();
                        }} else {{
                            let newItems = newData.filter(d => !knownUrls.has(d.url));
                            
                            if (newItems.length > 0) {{
                                console.log("Found " + newItems.length + " new items.");
                                newItems.forEach(item => knownUrls.add(item.url));
                                
                                let firstItem = newItems.shift(); 
                                slides.splice(idx + 1, 0, firstItem);
                                
                                if (newItems.length > 0) {{
                                    newItems.forEach(item => {{
                                        let min = idx + 2;
                                        let max = slides.length;
                                        if(min < max) {{
                                            let randomPos = Math.floor(Math.random() * (max - min)) + min;
                                            slides.splice(randomPos, 0, item);
                                        }} else {{
                                            slides.push(item);
                                        }}
                                    }});
                                }}
                                
                                clearInterval(slideTimer);
                                setTimeout(() => {{
                                    nextSlide();
                                    slideTimer = setInterval(nextSlide, {Config.TRANSITION_TIME});
                                }}, 500); 
                            }}
                            
                            if (newData.length < knownUrls.size) {{
                                 slides = newData;
                                 knownUrls = new Set(slides.map(s => s.url));
                                 idx = idx % slides.length;
                            }}
                        }}
                    }}
                }});
            }}

            fetchContent();
            setInterval(fetchContent, 30000); 
        </script>
    </body>
    </html>
    """

def get_remote_html(rel_path, dirs):
    """Generate the remote control HTML page."""
    import urllib.parse
    
    back_html = ''
    if rel_path:
        parent_path = os.path.dirname(rel_path)
        back_html = f'<a href="/remote?path={urllib.parse.quote(parent_path)}" class="btn back">⬆ Up Level</a>'

    folder_html = ""
    for d in dirs:
        new_rel = os.path.join(rel_path, d)
        folder_html += f'<a href="/remote?path={urllib.parse.quote(new_rel)}" class="btn folder">📁 {d}</a>'

    play_path_encoded = urllib.parse.quote(rel_path)
    current_display_name = rel_path if rel_path else "Root"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ background: #121212; color: #e0e0e0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; padding: 20px; text-align: center; }}
            h2 {{ font-weight: 300; margin-bottom: 10px; color: #fff; }}
            .path {{ font-family: monospace; color: #888; margin-bottom: 25px; font-size: 14px; word-break: break-all; }}
            .grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; max-width: 600px; margin: 0 auto; }}
            .btn {{ 
                display: block; padding: 18px; background: #2c2c2c; color: #fff; 
                text-decoration: none; border-radius: 8px; font-size: 16px; 
                transition: background 0.1s; border: 1px solid #333;
            }}
            .btn:active {{ background: #444; transform: scale(0.99); }}
            .play {{ background: #1db954; border-color: #1db954; color: #000; font-weight: bold; margin-bottom: 15px; }}
            .back {{ background: #444; margin-bottom: 10px; }}
            .folder {{ text-align: left; padding-left: 25px; }}
        </style>
    </head>
    <body>
        <h2>FrameCast Remote</h2>
        <div class="path">/{current_display_name}</div>
        <div class="grid">
            <a href="/remote/select?album={play_path_encoded}" class="btn play">▶ Play This Folder</a>
            {back_html}
            {folder_html}
        </div>
    </body>
    </html>
    """