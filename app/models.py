from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    videos = db.relationship('Video', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Video(db.Model):
    """Video model for storing video metadata"""
    __tablename__ = 'videos'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)  # in bytes
    duration = db.Column(db.Float)  # in seconds
    
    # Streaming options
    stream_type = db.Column(db.String(20), default='local')  # local, rtmp, hls
    rtmp_url = db.Column(db.String(500))  # RTMP base URL (e.g., rtmp://a.rtmp.youtube.com/live2/)
    stream_key = db.Column(db.String(500))  # Stream key (e.g., your YouTube stream key)
    hls_url = db.Column(db.String(500))   # HLS URL
    is_looping = db.Column(db.Boolean, default=True)
    
    # Status
    is_streaming = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Video {self.title}>'
    
    def get_full_rtmp_url(self):
        """Combine RTMP URL and stream key to get the full RTMP address"""
        if self.rtmp_url and self.stream_key:
            # Remove trailing slash if exists
            base_url = self.rtmp_url.rstrip('/')
            return f"{base_url}/{self.stream_key}"
        return self.rtmp_url


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))
