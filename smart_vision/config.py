"""
Configuration file for Smart Vision Assistant.

Contains all settings for camera, models, detection intervals,
3D projection parameters, and object size priors.
"""

# Camera Settings - OPTIMIZED FOR MAXIMUM FPS
# IP Camera Setup: Use your phone as a camera
# Option 1: IP Webcam (Android) - Install "IP Webcam" app
# Option 2: DroidCam (Android/iPhone) - Install "DroidCam" app
# Option 3: Default webcam - Set to 0

# IP Camera URLs (uncomment the one you want to use):
# CAMERA_SOURCE = "http://192.168.1.100:8080/video"  # IP Webcam default
# CAMERA_SOURCE = "http://192.168.1.100:4747/video"  # DroidCam default
# CAMERA_SOURCE = "http://10.0.0.100:8080/video"     # Alternative IP
CAMERA_SOURCE = 0  # Default webcam (change to IP camera URL above)

# For IP Webcam setup:
# 1. Install "IP Webcam" app on your Android phone
# 2. Open the app and start the server
# 3. Note the IP address shown (e.g., 192.168.1.100:8080)
# 4. Set CAMERA_SOURCE to "http://YOUR_IP:8080/video"
# 5. Make sure your phone and computer are on the same WiFi network

# For DroidCam setup:
# 1. Install "DroidCam" app on your phone
# 2. Install DroidCam client on your computer
# 3. Connect via WiFi and note the IP address
# 4. Set CAMERA_SOURCE to "http://YOUR_IP:4747/video"

CAMERA_WIDTH = 640   # Higher resolution for better detection
CAMERA_HEIGHT = 480  # Higher resolution for better detection
CAMERA_FPS = 30      # Optimized FPS for IP cameras

# Text-to-Speech
ENABLE_SPEECH = False  # Set to False to disable audio output for better performance

# Tesseract OCR Path (Windows only; comment out on macOS/Linux)
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Processing Intervals (ULTRA MAXIMUM SPEED)
DETECTION_INTERVAL = 1   # Run detection every frame for instant response
OCR_INTERVAL = 1         # Run OCR every frame for instant text detection

# Overlay Display Settings
OVERLAY_TIMEOUT_FRAMES = 30   # Auto-clear overlays after N frames (30 = 1s at 30fps)
MAX_OVERLAY_LINES = 3         # Maximum lines of text to display
FONT_SCALE = 0.7
FONT_THICKNESS = 2
FONT_COLOR = (255, 255, 255)  # White
BOX_2D_COLOR = (128, 0, 128)  # Purple for 2D bounding boxes
BOX_3D_COLOR = (255, 255, 255)  # White for 3D wireframe
DEPTH_ARROW_COLOR = (0, 255, 0)  # Green for depth indicator
BOX_THICKNESS = 2

# 3D Projection Camera Intrinsics
# These are reasonable defaults for a typical webcam at 640x480
# For accurate 3D, calibrate your camera using OpenCV calibration
CAMERA_FX = 600.0  # Focal length X (pixels)
CAMERA_FY = 600.0  # Focal length Y (pixels)
CAMERA_CX = 320.0  # Principal point X (image center)
CAMERA_CY = 240.0  # Principal point Y (image center)

# Object Size Priors for 3D Estimation
# Format: 'class_name': (length_m, width_m, height_m)
# These are approximate real-world dimensions in meters
OBJECT_PRIORS = {
    'person': (0.5, 0.5, 1.7),
    'bicycle': (1.8, 0.5, 1.0),
    'car': (4.5, 1.8, 1.5),
    'motorcycle': (2.0, 0.8, 1.2),
    'bus': (12.0, 2.5, 3.5),
    'truck': (8.0, 2.5, 3.0),
    'bottle': (0.08, 0.08, 0.25),
    'cup': (0.08, 0.08, 0.12),
    'keyboard': (0.4, 0.15, 0.02),
    'mouse': (0.1, 0.06, 0.04),
    'laptop': (0.35, 0.25, 0.02),
    'cell phone': (0.15, 0.07, 0.01),
    'book': (0.25, 0.20, 0.03),
    'chair': (0.5, 0.5, 1.0),
    'couch': (2.0, 0.9, 0.8),
    'bed': (2.0, 1.5, 0.6),
    'dining table': (1.5, 1.0, 0.75),
    'tv': (1.2, 0.1, 0.7),
    'backpack': (0.3, 0.15, 0.45),
    'umbrella': (1.0, 1.0, 0.05),
    'handbag': (0.3, 0.1, 0.25),
    'tie': (0.1, 0.1, 1.0),
    'suitcase': (0.6, 0.4, 0.2),
    'sports ball': (0.22, 0.22, 0.22),
    'baseball bat': (1.0, 0.07, 0.07),
    'skateboard': (0.8, 0.2, 0.15),
    'tennis racket': (0.7, 0.3, 0.03),
    'wine glass': (0.07, 0.07, 0.2),
    'fork': (0.18, 0.02, 0.01),
    'knife': (0.2, 0.02, 0.01),
    'spoon': (0.18, 0.04, 0.01),
    'bowl': (0.15, 0.15, 0.08),
    'banana': (0.2, 0.04, 0.04),
    'apple': (0.08, 0.08, 0.08),
    'orange': (0.08, 0.08, 0.08),
    'clock': (0.3, 0.05, 0.3),
    'vase': (0.15, 0.15, 0.25),
    'scissors': (0.2, 0.08, 0.02),
    'teddy bear': (0.3, 0.2, 0.35),
    'hair drier': (0.25, 0.1, 0.1),
    'toothbrush': (0.2, 0.02, 0.02),
}

# Model Settings (OPTIMIZED FOR 5+ OBJECTS)
YOLO_MODEL = "yolo11n.pt"  # YOLOv11 nano for speed (already smallest)
YOLO_CONFIDENCE = 0.3      # Lower threshold for more detections
YOLO_MAX_DETECTIONS = 8    # Increased for 5+ objects detection

# Depth Anything v2 Model
DEPTH_MODEL = "depth_anything_v2_vits.pth"  # Small model for speed
# Available: depth_anything_v2_vits.pth, depth_anything_v2_vitb.pth, depth_anything_v2_vitl.pth

# FLAN-T5 Model for AI Processing (ENABLED)
FLAN_MODEL = "google/flan-t5-small"  # Small model for speed and memory efficiency
ENABLE_AI_PROCESSING = True  # Enable AI processing for enhanced analysis

# Performance Settings (ULTRA-OPTIMIZED FOR 15+ FPS)
USE_GPU = False  # Set to False to force CPU for better stability
FRAME_SKIP_ON_TIMEOUT = True  # Skip frames when processing is slow
PROCESSING_TIMEOUT = 0.05     # Max 50ms per frame for 20 FPS target

# Depth Estimation Settings
DEPTH_SCALE_FACTOR = 10.0  # Scaling factor to convert depth map to approximate meters
# This is a rough calibration; adjust based on your camera and environment

