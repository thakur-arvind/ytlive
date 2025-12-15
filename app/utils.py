import subprocess
import os
import sys
from pathlib import Path
from threading import Thread

# Global dict to store streaming processes
streaming_processes = {}

def get_video_duration(file_path):
    """Get video duration using ffmpeg"""
    try:
        result = subprocess.run(
            ['ffmpeg', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1:noinfer_type=1', file_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        return float(result.stdout.strip())
    except Exception as e:
        print(f"Error getting video duration: {e}")
        return None


def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def push_to_rtmp(video_path, rtmp_url, loop=True):
    """
    Push video to RTMP server
    Requires ffmpeg to be installed
    """
    try:
        # Check if FFmpeg is available
        if not check_ffmpeg():
            print("ERROR: FFmpeg is not installed. Install it with: sudo apt-get install ffmpeg")
            return None
        
        # Validate RTMP URL format
        if not rtmp_url.startswith('rtmp://'):
            print(f"ERROR: Invalid RTMP URL format: {rtmp_url}")
            return None
        
        print(f"\n[RTMP] Starting stream: {video_path} → {rtmp_url}")
        print(f"[RTMP] Video bitrate: 2500k, Audio: 128k")
        print(f"[RTMP] Make sure your YouTube stream is PREPARED in YouTube Studio!")
        
        cmd = [
            'ffmpeg',
            '-re',                                    # Read input at native frame rate
            '-stream_loop', '-1' if loop else '0',  # Loop video
            '-i', video_path,                        # Input file
            '-c:v', 'libx264',                      # H.264 video codec
            '-preset', 'veryfast',                  # Fast encoding (was ultrafast)
            '-b:v', '2500k',                        # Video bitrate
            '-maxrate', '2500k',                    # Max bitrate
            '-bufsize', '5000k',                    # Buffer size
            '-pix_fmt', 'yuv420p',                  # Pixel format
            '-c:a', 'aac',                          # AAC audio codec
            '-b:a', '128k',                         # Audio bitrate
            '-ar', '44100',                         # Audio sample rate
            '-f', 'flv',                            # FLV format for RTMP
            '-fflags', 'nobuffer',                  # No buffer
            '-flags', 'low_delay',                  # Low delay
            '-rtbufsize', '3000k',                  # RTMP buffer size
            rtmp_url                                 # RTMP URL
        ]
        
        print(f"[RTMP] FFmpeg command: {' '.join(cmd)}\n")
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )
        
        # Log FFmpeg output in background thread
        def log_output():
            try:
                for line in iter(process.stderr.readline, ''):
                    if line:
                        print(f"[FFMPEG] {line.strip()}")
            except:
                pass
        
        log_thread = Thread(target=log_output, daemon=True)
        log_thread.start()
        
        return process
    except Exception as e:
        print(f"[ERROR] RTMP streaming error: {e}")
        return None


def push_to_hls(video_path, output_dir, loop=True):
    """
    Convert video to HLS format
    Requires ffmpeg to be installed
    """
    try:
        # Check if FFmpeg is available
        if not check_ffmpeg():
            print("ERROR: FFmpeg is not installed. Install it with: sudo apt-get install ffmpeg")
            return None
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, 'stream.m3u8')
        
        print(f"\n[HLS] Starting stream: {video_path} → {output_file}")
        
        cmd = [
            'ffmpeg',
            '-re',
            '-stream_loop', '-1' if loop else '0',
            '-i', video_path,
            '-c:v', 'libx264',                      # H.264 codec
            '-preset', 'ultrafast',
            '-b:v', '2500k',
            '-maxrate', '2500k',
            '-bufsize', '5000k',
            '-c:a', 'aac',                          # AAC audio codec
            '-b:a', '128k',
            '-hls_time', '10',                      # 10 second segments
            '-hls_list_size', '0',                  # Keep all segments
            '-hls_flags', 'delete_segments+append_list',
            output_file
        ]
        
        print(f"[HLS] FFmpeg command: {' '.join(cmd)}\n")
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )
        
        # Log FFmpeg output in background thread
        def log_output():
            try:
                for line in iter(process.stderr.readline, ''):
                    if line:
                        print(f"[FFMPEG] {line.strip()}")
            except:
                pass
        
        log_thread = Thread(target=log_output, daemon=True)
        log_thread.start()
        
        return process
    except Exception as e:
        print(f"[ERROR] HLS streaming error: {e}")
        return None


def validate_video_file(file_path):
    """Validate if file is a valid video"""
    try:
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', file_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        return 'video' in result.stdout
    except Exception as e:
        print(f"Error validating video: {e}")
        return False


def stop_streaming_process(video_id):
    """Stop a streaming process"""
    global streaming_processes
    if video_id in streaming_processes:
        try:
            process = streaming_processes[video_id]
            process.terminate()
            process.wait(timeout=5)
            del streaming_processes[video_id]
            print(f"[STREAM] Stopped streaming for video {video_id}")
            return True
        except subprocess.TimeoutExpired:
            process.kill()
            del streaming_processes[video_id]
            return True
        except Exception as e:
            print(f"[ERROR] Failed to stop stream: {e}")
            return False
    return False
