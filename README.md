# FrameCast 🖼️

A beautiful, feature-rich "self-hosted" Chromecast photo slideshow application that transforms your TV (or any screen with HDMI input port) into a digital photo frame with weather information and smart image management.

## ✨ Features

- **Smart Slideshow**: Automatic photo transitions with smooth fade effects
- **Weather Integration**: Real-time weather display with OpenWeatherMap
- **Remote Control**: Web-based interface for folder navigation and control
- **Image Processing**: Automatic image optimization with background blur
- **HEIF/HEIC Support**: Modern image format compatibility
- **Chromecast Management**: Auto-discovery and watchdog service
- **Flexible Sorting**: Chronological or random photo ordering
- **Docker Ready**: Easy deployment with Docker Compose

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Chromecast device on the same network
- Photo collection accessible to Docker

### Deployment Options

FrameCast offers three deployment modes to suit different needs:

#### 🎯 **Option 1: Quick Start (Recommended)**
Pre-built Docker image - fastest setup, no building required.

#### 🛠️ **Option 2: Development Mode**
Pre-built image with source code mounting for customization.

#### 🔧 **Option 3: Build from Source**
Full control - build the Docker image yourself.

---

### Docker Deployment (Build from Source)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/framecast.git
   cd framecast
   ```

2. **Configure your setup**
   ```bash
   # Edit docker-compose.yml and update:
   # 1. CHROMECAST_NAME to match your device
   # 2. Volume path to your photos directory
   # 3. Optional: Weather settings (OWM_API_KEY, LAT, LON)
   ```

3. **Update volume mapping**
   ```yaml
   volumes:
     - /path/to/your/photos:/app/images:ro
   ```

4. **Start FrameCast**
   ```bash
   docker-compose up --build -d
   ```

5. **Access the application**
   - Slideshow: `http://your-server-ip:8215/`
   - Remote: `http://your-server-ip:8215/remote`

---

### 🎯 Quick Start (Pre-built Image)
*Available once published to GitHub Container Registry*

1. **Create docker-compose.yml**
   ```yaml
   version: "3.8"
   services:
     framecast:
       image: ghcr.io/ex-rookie/framecast:latest
       container_name: framecast
       network_mode: host
       restart: unless-stopped
       environment:
         - CHROMECAST_NAME=Your Chromecast Name
         - IMAGE_FOLDER=/app/images
         - PORT=8215
       volumes:
         - /path/to/your/photos:/app/images:ro
   ```

2. **Start FrameCast**
   ```bash
   docker-compose up -d
   ```

---

### 🛠️ Development Mode (Live Code Changes)
*For users who want to customize the interface or functionality*

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/framecast.git
   cd framecast
   ```

2. **Enable development mode**
   ```bash
   # Edit docker-compose.yml and uncomment:
   # - ./app:/app/app:ro
   ```

3. **Start with pre-built image**
   ```yaml
   # Change docker-compose.yml from:
   build: .
   # To:
   image: ghcr.io/ex-rookie/framecast:latest
   ```

4. **Deploy and develop**
   ```bash
   docker-compose up -d
   # Make changes to app/ files
   docker-compose restart framecast  # Apply changes
   ```

### Manual Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables**
   ```bash
   export CHROMECAST_NAME="Your Chromecast Name"
   export IMAGE_FOLDER="/path/to/photos"
   export OWM_API_KEY="your_weather_api_key"
   export LAT="your_latitude"
   export LON="your_longitude"
   ```

3. **Run the application**
   ```bash
   python run.py
   ```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CHROMECAST_NAME` | "Living Room TV" | Name of your Chromecast device |
| `IMAGE_FOLDER` | "/app/images" | Root directory containing photos |
| `STARTUP_SUBFOLDER` | "" | Default subfolder to play on startup |
| `SHOW_OVERLAY` | "true" | Show weather and time overlay |
| `CHRONOLOGICAL` | "false" | Sort photos by date (true) or random (false) |
| `TRANSITION_TIME` | "30000" | Time between photo transitions in milliseconds |
| `OWM_API_KEY` | "" | OpenWeatherMap API key (optional) |
| `LAT` | "" | Latitude for weather data |
| `LON` | "" | Longitude for weather data |
| `PORT` | "8215" | Web server port |

### Weather Setup (Optional)

1. Get a free API key from [OpenWeatherMap](https://openweathermap.org/api)
2. Find your coordinates using [LatLong.net](https://www.latlong.net/)
3. Set the environment variables: `OWM_API_KEY`, `LAT`, `LON`

## 📱 Usage

### Automatic Operation
- FrameCast automatically discovers and launches on your Chromecast
- Photos transition every 30 seconds with smooth fades
- Weather updates every 15 minutes
- New photos are detected automatically

### Web Interfaces
- **Slideshow**: Navigate to `http://your-server:8215/`
- **Remote Control**: Navigate to `http://your-server:8215/remote`

### Remote Control Features
- Browse photo folders
- Select different albums
- Automatic Chromecast launching

## 🏗️ Project Structure

```
framecast/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Configuration management
│   ├── routes.py            # API endpoints and routes
│   ├── services.py          # Chromecast watchdog service
│   ├── state.py             # Global application state
│   ├── ui.py                # HTML template functions
│   └── utils.py             # Helper functions
├── .gitignore               # Git ignore rules
├── docker-compose.yml       # Docker deployment config
├── Dockerfile               # Docker build instructions
├── README.md                # This file
├── requirements.txt         # Python dependencies
└── run.py                   # Application entry point
```

## 🖼️ Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)
- BMP (.bmp)
- HEIF/HEIC (.heic, .heif)

## 🔧 Troubleshooting

### Common Issues

**Chromecast not found:**
- Ensure Docker container and Chromecast are on same network
- Check `CHROMECAST_NAME` matches exactly (case-sensitive)
- Verify `network_mode: host` is set in docker-compose.yml

**No images loading:**
- Check volume mount path exists and contains images
- Verify read permissions on photo directory
- Check logs: `docker-compose logs framecast`

**Weather not showing:**
- Verify `OWM_API_KEY`, `LAT`, `LON` are set correctly
- Check OpenWeatherMap API key is valid
- Weather is optional - app works without it

### Logs
```bash
# View logs
docker-compose logs -f framecast

# Restart service
docker-compose restart framecast
```

## 🔧 Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export CHROMECAST_NAME="Your Chromecast"
export IMAGE_FOLDER="/path/to/test/images"

# Run in development mode
python run.py
```

### Docker Development
```bash
# For live code changes, uncomment the source mount in docker-compose.yml:
# - ./app:/app/app:ro

# Build and run
docker-compose up --build

# View logs
docker-compose logs -f framecast

# Restart after code changes (when source is mounted)
docker-compose restart framecast
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [PyChromecast](https://github.com/home-assistant-libs/pychromecast) for Chromecast integration
- [Pillow](https://python-pillow.org/) for image processing
- [Flask](https://flask.palletsprojects.com/) for the web framework
- [OpenWeatherMap](https://openweathermap.org/) for weather data

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/yourusername/framecast/issues) page
2. Create a new issue with detailed information
3. Include logs and configuration details

---

**Made with ❤️ for digital photo enthusiasts**