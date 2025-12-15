#!/usr/bin/env python3
"""
Test script to verify FFmpeg installation and test RTMP streaming
"""

import subprocess
import sys

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFmpeg is installed!")
            # Print version info
            lines = result.stdout.decode().split('\n')[0]
            print(f"   {lines}")
            return True
    except FileNotFoundError:
        print("❌ FFmpeg is NOT installed!")
        print("\nInstall it with:")
        print("   Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("   macOS: brew install ffmpeg")
        print("   Windows: Download from https://ffmpeg.org/download.html")
        return False
    except Exception as e:
        print(f"❌ Error checking FFmpeg: {e}")
        return False

def check_ffprobe():
    """Check if FFprobe is installed"""
    try:
        result = subprocess.run(['ffprobe', '-version'], capture_output=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFprobe is installed!")
            return True
    except FileNotFoundError:
        print("❌ FFprobe is NOT installed (usually comes with FFmpeg)")
        return False

def test_rtmp_url(rtmp_url):
    """Test RTMP URL format"""
    if not rtmp_url.startswith('rtmp://'):
        print(f"❌ Invalid RTMP URL format: {rtmp_url}")
        print("   RTMP URLs should start with 'rtmp://'")
        return False
    print(f"✅ RTMP URL format is valid: {rtmp_url}")
    return True

def main():
    print("=" * 60)
    print("Video Streaming Setup Checker")
    print("=" * 60)
    print()
    
    # Check FFmpeg
    ffmpeg_ok = check_ffmpeg()
    print()
    
    # Check FFprobe
    ffprobe_ok = check_ffprobe()
    print()
    
    # Check YouTube RTMP URL format
    print("Testing RTMP URL validation:")
    youtube_rtmp = "rtmp://a.rtmp.youtube.com/live2/YOUR_STREAM_KEY"
    test_rtmp_url(youtube_rtmp)
    print()
    
    # Summary
    print("=" * 60)
    if ffmpeg_ok and ffprobe_ok:
        print("✅ All systems ready! You can start streaming.")
    else:
        print("⚠️  Please install missing components before streaming.")
    print("=" * 60)

if __name__ == '__main__':
    main()
