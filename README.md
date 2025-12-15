# Video Streaming Platform

A Flask-based web application for uploading, streaming, and managing videos with support for local playback, RTMP streaming, and HLS streaming.

## Features

- **User Authentication**: Register and login system with secure password hashing
- **Video Management**: Upload local videos with drag-and-drop support
- **Video Playback**: Stream videos with loop support
- **RTMP Streaming**: Push videos to RTMP servers (e.g., Twitch, YouTube Live)
- **HLS Streaming**: Convert and stream videos via HLS protocol
- **Responsive Design**: Mobile-friendly interface
- **Dashboard**: View and manage all uploaded videos

## Tech Stack

- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login
- **Database**: SQLite (development)
- **Frontend**: Bootstrap 5, Vanilla JavaScript
- **Video Processing**: FFmpeg (optional, for advanced features)

## Installation

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- FFmpeg (optional, for RTMP/HLS streaming)

### Setup

1. **Clone or navigate to project directory**
```bash
cd /home/arvind/Downloads/chandan
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize database**
```bash
python run.py
```

## Running the Application

```bash
python run.py
```

The application will be available at `http://localhost:5000`

## Usage

### 1. Register/Login
- Go to the registration page and create an account
- Login with your credentials

### 2. Upload Videos
- Click on "Dashboard"
- Use the upload area to drag and drop or select a video file
- Add a title and description
- Wait for upload to complete

### 3. Play Videos
- Click the "Play" button on any video
- The video will start playing in fullscreen player
- Click "Configure Stream Settings" to modify playback options

### 4. Configure Streaming
- Choose streaming type:
  - **Local**: Play video directly from server
  - **RTMP**: Push to streaming server (Twitch, YouTube, etc.)
  - **HLS**: Generate HTTP Live Streaming format
- Enter the appropriate URL
- Enable/disable looping
- Save changes

## Project Structure

```
/home/arvind/Downloads/chandan/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # Database models (User, Video)
│   ├── routes.py             # API and view routes
│   ├── utils.py              # Utility functions
│   ├── templates/            # HTML templates
│   │   ├── base.html         # Base template
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── player.html
│   │   └── profile.html
│   └── static/
│       ├── css/
│       │   └── style.css     # Custom styles
│       ├── js/
│       │   └── main.js       # JavaScript functionality
│       └── uploads/          # User uploaded videos
├── config.py                 # Configuration management
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
└── .gitignore
```

## API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Dashboard
- `GET /dashboard/` - Dashboard home
- `GET /dashboard/profile` - User profile

### Video Management
- `POST /video/upload` - Upload video
- `GET /video/<id>/play` - Play video
- `GET /video/<id>/stream` - Stream video file
- `POST /video/<id>/delete` - Delete video
- `POST /video/<id>/configure` - Configure streaming
- `GET /video/<id>/info` - Get video information

## Configuration

Edit `config.py` to customize:
- Maximum file upload size
- Allowed video extensions
- Session timeout
- Database location

## Security Notes

- Change `SECRET_KEY` in production
- Set `SESSION_COOKIE_SECURE = True` when using HTTPS
- Use a proper database (PostgreSQL) in production
- Implement rate limiting for API endpoints
- Add CORS headers if needed
- Validate all user inputs

## FFmpeg Setup (Optional)

For RTMP and HLS streaming features:

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

## Troubleshooting

### Video upload fails
- Check file size (max 500MB)
- Verify file format is supported
- Ensure app/static/uploads directory exists

### RTMP streaming not working
- Verify FFmpeg is installed
- Check RTMP URL format
- Ensure firewall allows outbound connections

### Database errors
- Delete `app.db` and restart app to reset database
- Check file permissions on app directory

## Future Enhancements

- Real-time transcoding with FFmpeg
- Video thumbnail generation
- Advanced search and filtering
- Video sharing and permissions
- Integration with streaming platforms
- Analytics dashboard
- Mobile app

## License

MIT License

## Support

For issues or questions, please create an issue or contact the development team.
# ytlive
