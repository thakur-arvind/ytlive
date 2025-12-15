from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify, send_file
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import User, Video
from app.utils import push_to_rtmp, push_to_hls, stop_streaming_process, streaming_processes
import os
import subprocess
from datetime import datetime

# Create blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
video_bp = Blueprint('video', __name__, url_prefix='/video')


# ==================== MAIN ROUTES ====================
@main_bp.route('/')
def index():
    """Home page - redirect based on auth status"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))


# ==================== AUTH ROUTES ====================
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return redirect(url_for('auth.register'))
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Username and password required.', 'danger')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=request.form.get('remember_me'))
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


# ==================== DASHBOARD ROUTES ====================
@dashboard_bp.route('/')
@login_required
def index():
    """Dashboard home"""
    videos = current_user.videos.all()
    return render_template('dashboard.html', videos=videos)


@dashboard_bp.route('/profile')
@login_required
def profile():
    """User profile"""
    return render_template('profile.html', user=current_user)


# ==================== VIDEO ROUTES ====================
@video_bp.route('/upload', methods=['POST'])
@login_required
def upload_video():
    """Handle video upload"""
    try:
        if 'video' not in request.files:
            return jsonify({'success': False, 'message': 'No video file provided'}), 400
        
        file = request.files['video']
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        # Check file extension
        filename = secure_filename(file.filename)
        file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        
        if file_ext not in current_app.config['ALLOWED_VIDEO_EXTENSIONS']:
            return jsonify({'success': False, 'message': f'Invalid file type. Allowed: {", ".join(current_app.config["ALLOWED_VIDEO_EXTENSIONS"])}'}), 400
        
        # Generate unique filename
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
        new_filename = timestamp + filename
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], new_filename)
        
        # Save file
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        
        # Create video record
        title = request.form.get('title', filename)
        description = request.form.get('description', '')
        
        video = Video(
            user_id=current_user.id,
            title=title,
            description=description,
            filename=new_filename,
            file_path=file_path,
            file_size=file_size,
            stream_type='local'
        )
        
        db.session.add(video)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Video uploaded successfully',
            'video_id': video.id,
            'filename': new_filename
        }), 201
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@video_bp.route('/<int:video_id>/delete', methods=['POST'])
@login_required
def delete_video(video_id):
    """Delete video"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        # Delete file
        if os.path.exists(video.file_path):
            os.remove(video.file_path)
        
        # Delete record
        db.session.delete(video)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Video deleted successfully'}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@video_bp.route('/<int:video_id>/play')
@login_required
def play_video(video_id):
    """Play video"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return redirect(url_for('auth.login'))
    
    return render_template('player.html', video=video)


@video_bp.route('/<int:video_id>/stream')
@login_required
def stream_video(video_id):
    """Stream video file"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    if not os.path.exists(video.file_path):
        return jsonify({'error': 'File not found'}), 404
    
    return send_file(video.file_path, mimetype='video/mp4')


@video_bp.route('/<int:video_id>/configure', methods=['POST'])
@login_required
def configure_streaming(video_id):
    """Configure RTMP/HLS streaming"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        stream_type = request.json.get('stream_type', 'local')
        rtmp_url = request.json.get('rtmp_url', '')
        stream_key = request.json.get('stream_key', '')
        hls_url = request.json.get('hls_url', '')
        is_looping = request.json.get('is_looping', True)
        
        # Validate stream type
        if stream_type not in ['local', 'rtmp', 'hls']:
            return jsonify({'success': False, 'message': 'Invalid stream type'}), 400
        
        # Validate URLs if provided
        if stream_type == 'rtmp' and not rtmp_url:
            return jsonify({'success': False, 'message': 'RTMP URL required'}), 400
        
        if stream_type == 'rtmp' and not stream_key:
            return jsonify({'success': False, 'message': 'Stream Key required'}), 400
        
        if stream_type == 'hls' and not hls_url:
            return jsonify({'success': False, 'message': 'HLS URL required'}), 400
        
        # Update video
        video.stream_type = stream_type
        video.rtmp_url = rtmp_url if stream_type == 'rtmp' else None
        video.stream_key = stream_key if stream_type == 'rtmp' else None
        video.hls_url = hls_url if stream_type == 'hls' else None
        video.is_looping = is_looping
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Streaming configured successfully'}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@video_bp.route('/<int:video_id>/info')
@login_required
def get_video_info(video_id):
    """Get video information as JSON"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({
        'id': video.id,
        'title': video.title,
        'description': video.description,
        'stream_type': video.stream_type,
        'rtmp_url': video.rtmp_url,
        'stream_key': video.stream_key,
        'hls_url': video.hls_url,
        'is_looping': video.is_looping,
        'is_streaming': video.is_streaming,
        'created_at': video.created_at.isoformat()
    })


@video_bp.route('/<int:video_id>/start-streaming', methods=['POST'])
@login_required
def start_streaming(video_id):
    """Start streaming video to RTMP/HLS"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    # Check if already streaming
    if video.is_streaming:
        return jsonify({'success': False, 'message': 'Video is already streaming'}), 400
    
    # Check if file exists
    if not os.path.exists(video.file_path):
        return jsonify({'success': False, 'message': 'Video file not found'}), 404
    
    # Debug logging
    print(f"\n[DEBUG] Video {video_id} streaming check:")
    print(f"  Stream Type: {video.stream_type}")
    print(f"  RTMP URL: {video.rtmp_url}")
    print(f"  Stream Key: {'***' if video.stream_key else 'NOT SET'}")
    
    try:
        if video.stream_type == 'rtmp':
            if not video.rtmp_url:
                print(f"[ERROR] RTMP URL not set")
                return jsonify({'success': False, 'message': 'RTMP URL not configured. Go to Dashboard → Configure'}), 400
            
            if not video.stream_key:
                print(f"[ERROR] Stream Key not set")
                return jsonify({'success': False, 'message': 'Stream Key not configured. Go to Dashboard → Configure'}), 400
            
            # Get full RTMP URL (base + key)
            full_rtmp_url = video.get_full_rtmp_url()
            print(f"[INFO] Full RTMP URL: {full_rtmp_url}")
            
            # Start RTMP streaming
            process = push_to_rtmp(video.file_path, full_rtmp_url, video.is_looping)
            if not process:
                return jsonify({'success': False, 'message': 'FFmpeg failed to start. Check server logs and ensure FFmpeg is installed'}), 500
            
            # Store process for later cleanup
            streaming_processes[video_id] = process
            video.is_streaming = True
            db.session.commit()
            
            print(f"[STREAM] Video {video_id} streaming started to RTMP: {full_rtmp_url}")
            
            return jsonify({
                'success': True, 
                'message': 'RTMP streaming started successfully',
                'note': 'Keep this page open to continue streaming'
            }), 200
        
        elif video.stream_type == 'hls':
            if not video.hls_url:
                return jsonify({'success': False, 'message': 'HLS URL not configured'}), 400
            
            # Create HLS directory
            hls_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], f'hls_{video_id}')
            process = push_to_hls(video.file_path, hls_dir, video.is_looping)
            if not process:
                return jsonify({'success': False, 'message': 'Failed to start HLS streaming'}), 500
            
            video.is_streaming = True
            db.session.commit()
            
            return jsonify({
                'success': True, 
                'message': 'HLS streaming started successfully',
                'hls_url': video.hls_url
            }), 200
        
        else:
            return jsonify({'success': False, 'message': 'Invalid stream type'}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


@video_bp.route('/<int:video_id>/stop-streaming', methods=['POST'])
@login_required
def stop_streaming(video_id):
    """Stop streaming video"""
    video = Video.query.get_or_404(video_id)
    
    # Check ownership
    if video.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        # Stop the streaming process
        stop_streaming_process(video_id)
        
        video.is_streaming = False
        db.session.commit()
        
        print(f"[STREAM] Video {video_id} streaming stopped")
        
        return jsonify({'success': True, 'message': 'Streaming stopped'}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
