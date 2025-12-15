#!/usr/bin/env python3
"""
YouTube RTMP Streaming Troubleshooting Guide
"""

import subprocess

def test_youtube_rtmp():
    """Test YouTube RTMP connectivity"""
    print("=" * 70)
    print("YouTube RTMP Streaming Troubleshooting")
    print("=" * 70)
    print()
    
    print("⚠️  IMPORTANT: Before streaming, you MUST:")
    print()
    print("1. Go to YouTube Studio → Settings → Stream Key")
    print("   - Copy your stream key (keep it secret!)")
    print()
    print("2. Go to the 'Manage' tab")
    print("   - Create a new LIVE EVENT and set status to 'SCHEDULED'")
    print("   - Do NOT start the broadcast yet")
    print()
    print("3. In our app:")
    print("   - RTMP URL: rtmp://a.rtmp.youtube.com/live2/")
    print("   - Stream Key: [paste your key here]")
    print()
    
    print("=" * 70)
    print("Common Error Solutions:")
    print("=" * 70)
    print()
    
    print("❌ Error: 'Input/output error'")
    print("   ✓ Solution:")
    print("     1. Verify your YouTube stream key is ACTIVE")
    print("     2. Go to YouTube Studio → Settings → Stream Key")
    print("     3. Regenerate if needed (old keys expire)")
    print("     4. Make sure NO OTHER app is using the same key")
    print("     5. Check internet connection is stable")
    print()
    
    print("❌ Error: 'Connection refused'")
    print("   ✓ Solution:")
    print("     1. Check firewall allows outbound RTMP (port 1935)")
    print("     2. Try using a different network (hotspot)")
    print("     3. YouTube RTMP might be temporarily down")
    print()
    
    print("❌ Video shows 'Offline' on YouTube")
    print("   ✓ Solution:")
    print("     1. The stream might still be connecting (wait 10-20 seconds)")
    print("     2. Refresh YouTube Studio page")
    print("     3. Check the stream key is correct")
    print("     4. Verify video bitrate is good (check FFmpeg output)")
    print()
    
    print("=" * 70)
    print("Stream Key Safety:")
    print("=" * 70)
    print()
    print("🔐 Your stream key is SECRET - never share it!")
    print("   - It's shown as ••••• in the dashboard for security")
    print("   - If leaked, regenerate it immediately in YouTube Studio")
    print()
    
    print("=" * 70)
    print("Testing RTMP Connection:")
    print("=" * 70)
    print()
    
    try:
        result = subprocess.run(
            ['ffmpeg', '-h', 'protocol=rtmp'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✅ FFmpeg supports RTMP protocol")
            print()
            print("RTMP Options available:")
            for line in result.stderr.split('\n')[:10]:
                if line.strip():
                    print(f"   {line}")
        else:
            print("⚠️  FFmpeg RTMP support issue")
    except Exception as e:
        print(f"⚠️  Could not check RTMP support: {e}")
    
    print()
    print("=" * 70)
    print("Next Steps:")
    print("=" * 70)
    print()
    print("1. Get your YouTube stream key from YouTube Studio")
    print("2. Enter it in the app configuration")
    print("3. Click 'Start Live Streaming'")
    print("4. Watch the terminal for FFmpeg output")
    print("5. Check YouTube Studio for incoming stream")
    print()

if __name__ == '__main__':
    test_youtube_rtmp()
