# Smart Vision Assistant 🎥🤖

A real-time computer vision application that combines 2D object detection, 3D depth estimation, OCR, and AI-powered natural language processing to create an intelligent visual assistant.

## Features

- **2D Object Detection**: YOLOv11 for detecting 80+ COCO classes (person, bicycle, keyboard, etc.)
- **3D Perception**: Depth Anything v2 for monocular depth estimation and 3D bounding box projection
- **Text Recognition**: Tesseract OCR for extracting text from video frames
- **AI Processing**: FLAN-T5 for generating natural language responses, summaries, and Q&A
- **Text-to-Speech**: pyttsx3 for audio feedback
- **Real-time Performance**: Optimized for <250ms per frame with frame skipping and non-blocking operations

## Visualizations

The app overlays information directly on the live video feed:

- **Purple 2D boxes**: Object bounding boxes with class labels and confidence
- **White 3D wireframes**: Projected 3D bounding boxes showing depth and orientation
- **Green depth arrows**: Visual indicators of object distance
- **Text overlays**: AI-generated natural language responses with emoji prefixes
  - 👁️ Object detection with 3D info
  - 🤔 Question detection and answers
  - 🧠 Text detection and summaries

## Installation

### Prerequisites

1. **Python 3.8+** (tested on Python 3.10)
2. **Tesseract OCR** (system package)
3. **CUDA-capable GPU** (optional but recommended for real-time performance)

### System Dependencies

#### Windows
```bash
# Download and install Tesseract OCR
# https://github.com/UB-Mannheim/tesseract/wiki
# Default path: C:\Program Files\Tesseract-OCR\tesseract.exe
```

#### macOS
```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

### Python Setup

1. **Clone or create the project directory**:
```bash
cd smart_vision
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install Depth Anything v2** (from GitHub):
```bash
# Clone the repository
git clone https://github.com/DepthAnything/Depth-Anything-V2.git
cd Depth-Anything-V2

# Install
pip install -e .
cd ..
```

4. **Download model weights**:

YOLOv11 (automatic on first run):
- The app will automatically download `yolo11n.pt` on first run

Depth Anything v2 (manual download):
- Download `depth_anything_v2_vits.pth` from [Depth Anything v2 Releases](https://github.com/DepthAnything/Depth-Anything-V2/releases)
- Place in the `smart_vision/` directory, or update `DEPTH_MODEL` path in `config.py`

FLAN-T5 (automatic):
- Downloaded automatically from Hugging Face on first run

## Configuration

Edit `config.py` to customize settings:

### Camera Setup

```python
# Webcam
CAMERA_SOURCE = 0

# DroidCam (IP Webcam)
CAMERA_SOURCE = "http://192.168.1.10:4747/video"
```

#### DroidCam Setup (Use Phone as Webcam)

1. Install **DroidCam** app on your phone (Android/iOS)
2. Install **DroidCam Client** on your PC from [dev47apps.com](https://www.dev47apps.com/)
3. Connect phone and PC to same WiFi network
4. Open DroidCam app on phone, note the IP address (e.g., `http://192.168.1.10:4747/video`)
5. Update `CAMERA_SOURCE` in `config.py`
6. The app will automatically fallback to webcam (0) if connection fails

### Performance Tuning

```python
# Run detection every N frames (higher = faster)
DETECTION_INTERVAL = 1  # 1 = every frame, 2 = every other frame

# Run OCR every N frames (OCR is slow)
OCR_INTERVAL = 5  # 5 = every 5th frame

# Max objects to detect (fewer = faster)
YOLO_MAX_DETECTIONS = 3
```

### 3D Calibration

For accurate 3D estimation, calibrate your camera:

```python
# Camera intrinsics (default for typical webcam at 640x480)
CAMERA_FX = 600.0  # Focal length X
CAMERA_FY = 600.0  # Focal length Y
CAMERA_CX = 320.0  # Principal point X (usually width/2)
CAMERA_CY = 240.0  # Principal point Y (usually height/2)

# Depth scaling (tune based on your environment)
DEPTH_SCALE_FACTOR = 10.0  # Higher = objects appear closer
```

To calibrate properly, use OpenCV's calibration tools with a checkerboard pattern.

## Usage

### Basic Usage

```bash
# Run from project root
python -m smart_vision.main

# Or run directly
cd smart_vision
python main.py
```

### Keyboard Controls

- **`q`**: Quit application
- **`s`**: Toggle speech on/off
- **`d`**: Toggle depth visualization overlay

### Expected Behavior

1. **Object Detection**: Point camera at objects (bicycle, keyboard, bottle, etc.)
   - Purple boxes appear around detected objects
   - 3D wireframe shows depth and orientation
   - AI speaks: "👁️ That looks like a bicycle at (250,150). Depth: 2.1m, oriented 5° right."

2. **Text Recognition**: Point camera at text (books, signs, screens)
   - Text is extracted every 5th frame
   - Questions (containing '?') are answered
   - Paragraphs are summarized
   - AI speaks: "🧠 Detected text: 'Machine Learning...' 💬 A guide to ML concepts."

3. **Combined**: Both objects and text in view
   - Shows object info + text summary
   - Multi-line overlay with both responses

## Performance Optimization

### For Real-time Performance (<250ms/frame):

1. **Use GPU**: Ensure CUDA is available
   ```python
   USE_GPU = True  # in config.py
   ```

2. **Reduce intervals**:
   ```python
   DETECTION_INTERVAL = 2  # Run detection every other frame
   OCR_INTERVAL = 10  # Run OCR less frequently
   ```

3. **Use smaller models**:
   - YOLOv11n (nano) - already default
   - Depth Anything v2 small (vits) - already default
   - FLAN-T5 small - already default

4. **Limit detections**:
   ```python
   YOLO_MAX_DETECTIONS = 1  # Process only best detection
   ```

### Troubleshooting

**Slow FPS (<10)**:
- Check if GPU is being used: Look for "cuda" in startup logs
- Increase `DETECTION_INTERVAL` and `OCR_INTERVAL`
- Reduce resolution in config

**No depth visualization**:
- Ensure Depth Anything v2 is installed correctly
- Download pretrained weights (`depth_anything_v2_vits.pth`)
- Check for errors in console

**OCR not working**:
- Verify Tesseract is installed: `tesseract --version`
- Update `TESSERACT_PATH` in config.py (Windows)
- Ensure text is clear and well-lit in camera view

**Speech not working**:
- Check pyttsx3 installation: `pip install --upgrade pyttsx3`
- Try disabling/re-enabling with 's' key
- Check system audio settings

**Camera not connecting**:
- For webcam: Try different indices (0, 1, 2)
- For DroidCam: Verify IP address and WiFi connection
- Check firewall settings

## Architecture

```
smart_vision/
├── config.py          # Configuration and settings
├── main.py           # Main entry point and application loop
├── detector.py       # YOLOv11 + Depth Anything v2 (2D/3D detection)
├── text_reader.py    # Tesseract OCR (text extraction)
├── ai_processor.py   # FLAN-T5 (natural language generation)
├── speaker.py        # pyttsx3 (text-to-speech)
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

### Processing Pipeline

1. **Capture**: Read frame from camera (cv2.VideoCapture)
2. **Detection** (every N frames):
   - YOLOv11 detects 2D objects
   - Depth Anything v2 estimates depth map
   - Combine to project 3D bounding boxes
3. **OCR** (every 5N frames):
   - Preprocess frame for text clarity
   - Extract text with Tesseract
   - Classify as question/paragraph
4. **AI Processing**:
   - Generate natural language response
   - Combine object + text info
   - Queue for text-to-speech
5. **Visualization**:
   - Draw 2D purple boxes
   - Draw 3D white wireframes
   - Draw depth arrows
   - Overlay text responses with semi-transparent background
6. **Display**: Show frame with all overlays

## Technical Details

### 3D Estimation Algorithm

1. **Depth Extraction**: Get median depth value within 2D bounding box
2. **Size Prior**: Use known real-world dimensions for each COCO class
3. **Back-projection**: Convert 2D bbox center + depth to 3D position
   ```
   X = (x - cx) * Z / fx
   Y = (y - cy) * Z / fy
   Z = depth
   ```
4. **3D Box Construction**: Create 8 corners using size prior and assumed orientation
5. **Projection**: Project 3D corners back to 2D image plane using camera matrix

### Camera Intrinsics

The 3D projection uses a pinhole camera model:
```
K = [fx  0  cx]
    [0  fy  cy]
    [0   0   1]
```

Default values assume a typical webcam. For better accuracy, calibrate your specific camera.

## License

This project is provided as-is for educational and research purposes.

## Credits

- **YOLOv11**: Ultralytics (https://github.com/ultralytics/ultralytics)
- **Depth Anything v2**: LiheYoung (https://github.com/DepthAnything/Depth-Anything-V2)
- **FLAN-T5**: Google Research (https://huggingface.co/google/flan-t5-small)
- **Tesseract OCR**: Google (https://github.com/tesseract-ocr/tesseract)

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all dependencies are installed correctly
3. Review console output for error messages
4. Ensure camera permissions are granted

---

**Enjoy your Smart Vision Assistant! 🚀🎥🤖**

