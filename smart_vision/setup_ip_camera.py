"""
IP Camera Setup Helper
Helps you configure your phone as an IP camera for Smart Vision Assistant.
"""

import cv2
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config

def test_camera_url(url):
    """Test if a camera URL is working."""
    print(f"🔍 Testing camera URL: {url}")
    
    cap = cv2.VideoCapture(url)
    
    if not cap.isOpened():
        print(f"❌ Failed to connect to: {url}")
        return False
    
    # Try to read a frame
    ret, frame = cap.read()
    cap.release()
    
    if ret and frame is not None:
        print(f"✅ Camera working! Resolution: {frame.shape[1]}x{frame.shape[0]}")
        return True
    else:
        print(f"❌ Camera connected but no frames received from: {url}")
        return False

def find_camera():
    """Try to find available cameras."""
    print("🔍 Scanning for available cameras...")
    
    # Common IP camera URLs to try
    common_urls = [
        "http://192.168.1.100:8080/video",  # IP Webcam default
        "http://192.168.1.101:8080/video",
        "http://192.168.1.102:8080/video",
        "http://192.168.1.103:8080/video",
        "http://192.168.1.104:8080/video",
        "http://192.168.1.105:8080/video",
        "http://192.168.0.100:8080/video",
        "http://192.168.0.101:8080/video",
        "http://192.168.0.102:8080/video",
        "http://192.168.0.103:8080/video",
        "http://192.168.0.104:8080/video",
        "http://192.168.0.105:8080/video",
        "http://10.0.0.100:8080/video",
        "http://10.0.0.101:8080/video",
        "http://192.168.1.100:4747/video",  # DroidCam default
        "http://192.168.1.101:4747/video",
        "http://192.168.1.102:4747/video",
        "http://192.168.1.103:4747/video",
        "http://192.168.1.104:4747/video",
        "http://192.168.1.105:4747/video",
    ]
    
    working_cameras = []
    
    for url in common_urls:
        if test_camera_url(url):
            working_cameras.append(url)
    
    # Test default webcam
    if test_camera_url(0):
        working_cameras.append(0)
    
    return working_cameras

def update_config(camera_url):
    """Update config.py with the selected camera URL."""
    config_path = os.path.join(os.path.dirname(__file__), 'config.py')
    
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        
        # Replace the CAMERA_SOURCE line
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.startswith('CAMERA_SOURCE = '):
                if isinstance(camera_url, int):
                    lines[i] = f'CAMERA_SOURCE = {camera_url}  # Default webcam'
                else:
                    lines[i] = f'CAMERA_SOURCE = "{camera_url}"  # IP camera'
                break
        
        with open(config_path, 'w') as f:
            f.write('\n'.join(lines))
        
        print(f"✅ Updated config.py with camera: {camera_url}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to update config.py: {e}")
        return False

def main():
    print("📱 Smart Vision Assistant - IP Camera Setup")
    print("=" * 50)
    print()
    
    print("📋 Setup Instructions:")
    print("1. Install 'IP Webcam' app on your Android phone")
    print("2. Open the app and start the server")
    print("3. Note the IP address shown (e.g., 192.168.1.100:8080)")
    print("4. Make sure your phone and computer are on the same WiFi")
    print()
    
    # Find working cameras
    working_cameras = find_camera()
    
    if not working_cameras:
        print("❌ No cameras found!")
        print()
        print("💡 Troubleshooting:")
        print("- Make sure IP Webcam app is running on your phone")
        print("- Check that both devices are on the same WiFi network")
        print("- Try manually entering your phone's IP address")
        print()
        
        # Manual input
        manual_url = input("Enter your phone's IP camera URL (or press Enter to skip): ").strip()
        if manual_url:
            if test_camera_url(manual_url):
                if update_config(manual_url):
                    print("✅ Configuration updated successfully!")
                else:
                    print("❌ Failed to update configuration")
            else:
                print("❌ Manual URL not working")
        return
    
    print(f"✅ Found {len(working_cameras)} working camera(s):")
    for i, camera in enumerate(working_cameras):
        if camera == 0:
            print(f"  {i+1}. Default webcam")
        else:
            print(f"  {i+1}. {camera}")
    
    print()
    
    # Let user choose
    while True:
        try:
            choice = input(f"Select camera (1-{len(working_cameras)}) or press Enter for default webcam: ").strip()
            
            if not choice:
                selected_camera = 0
                break
            
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(working_cameras):
                selected_camera = working_cameras[choice_idx]
                break
            else:
                print("❌ Invalid choice. Please try again.")
        except ValueError:
            print("❌ Please enter a number or press Enter.")
    
    # Update configuration
    if update_config(selected_camera):
        print("✅ Configuration updated successfully!")
        print()
        print("🚀 You can now run: python smart_vision_optimized_final.py")
    else:
        print("❌ Failed to update configuration")

if __name__ == "__main__":
    main()
