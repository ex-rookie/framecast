import time
import threading
import pychromecast
from pychromecast.controllers.dashcast import DashCastController
from .config import Config
from .utils import get_local_ip

class ChromecastService:
    def __init__(self):
        self.running = False
        self.watchdog_thread = None
    
    def trigger_reload(self):
        """Trigger Chromecast to reload the slideshow."""
        browser = None
        try:
            chromecasts, browser = pychromecast.get_chromecasts()
            cast = next((cc for cc in chromecasts if cc.name == Config.CHROMECAST_NAME), None)
            if cast:
                cast.wait()
                dcast = DashCastController()
                cast.register_handler(dcast)
                ip = get_local_ip()
                dcast.load_url(f"http://{ip}:{Config.PORT}/", force=True)
        except Exception as e:
            print(f"Error triggering Chromecast reload: {e}")
        finally:
            if browser:
                browser.stop_discovery()
    
    def start_watchdog(self):
        """Start the Chromecast watchdog service."""
        if self.running:
            return
        
        self.running = True
        self.watchdog_thread = threading.Thread(target=self._watchdog_loop, daemon=True)
        self.watchdog_thread.start()
        print(f"Started Chromecast watchdog for {Config.CHROMECAST_NAME}")
    
    def stop_watchdog(self):
        """Stop the Chromecast watchdog service."""
        self.running = False
        if self.watchdog_thread:
            self.watchdog_thread.join(timeout=5)
    
    def _watchdog_loop(self):
        """Main watchdog loop that monitors and launches Chromecast."""
        time.sleep(10)  # Initial delay
        
        while self.running:
            browser = None
            try:
                chromecasts, browser = pychromecast.get_chromecasts()
                cast = next((cc for cc in chromecasts if cc.name == Config.CHROMECAST_NAME), None)
                
                if cast:
                    cast.wait()
                    # Check if TV is idle (app_id is None or default)
                    if cast.status.app_id == 'E8C28D3C' or cast.status.app_id is None:
                        print("Chromecast idle. Launching FrameCast.")
                        dcast = DashCastController()
                        cast.register_handler(dcast)
                        dcast.launch()
                        time.sleep(5)
                        ip = get_local_ip()
                        dcast.load_url(f"http://{ip}:{Config.PORT}/", force=True)
                else:
                    print(f"Chromecast '{Config.CHROMECAST_NAME}' not found.")
                    
            except Exception as e:
                print(f"Watchdog error: {e}")
            finally:
                if browser:
                    browser.stop_discovery()
            
            time.sleep(60)  # Check every minute

# Global service instance
chromecast_service = ChromecastService()