# Quick Setup Guide for Smart Vision Assistant

## Step-by-Step Installation

### 1. System Requirements

- **Windows 10/11**, macOS, or Linux
- **Python 3.8+** (Download from [python.org](https://www.python.org/downloads/))
- **Webcam** or **DroidCam** for mobile camera
- **8GB+ RAM** (16GB recommended for GPU acceleration)
- **NVIDIA GPU** with CUDA (optional but recommended)

### 2. Install System Dependencies

#### Windows

1. **Install Python** (if not already installed):
   - Download from [python.org](https://www.python.org/downloads/)
   - Check "Add Python to PATH" during installation

2. **Install Tesseract OCR**:
   - Download installer from [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
   - Install to default location: `C:\Program Files\Tesseract-OCR\`
   - Or update `TESSERACT_PATH` in `config.py` if installed elsewhere

3. **Install CUDA** (optional, for GPU acceleration):
   - Download from [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
   - Install PyTorch with CUDA support (see step 3)

#### macOS

```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Tesseract
brew install tesseract

# Install Python (if needed)
brew install python@3.10
```

#### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt-get update

# Install Python and dependencies
sudo apt-get install python3 python3-pip

# Install Tesseract OCR
sudo apt-get install tesseract-ocr

# Install portaudio (for pyttsx3)
sudo apt-get install portaudio19-dev
```

### 3. Install Python Dependencies

Open a terminal/command prompt in the `smart_vision` directory:

```bash
# Navigate to project directory
cd smart_vision

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

# For GPU support (NVIDIA CUDA), use:
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 4. Install Depth Anything v2

**Option A: Easy Installation (Recommended)**
```bash
# Install via Hugging Face Transformers (includes Depth Anything v2)
pip install transformers>=4.30.0

# This automatically downloads the small model (~100MB)
# No manual download needed!
```

**Option B: Manual Installation (Advanced)**
```bash
# If you prefer to use the original repository:
git clone https://github.com/DepthAnything/Depth-Anything-V2.git
cd Depth-Anything-V2

# Install dependencies
pip install -r requirements.txt

# The repository can be used directly (no pip install needed)
cd ..
```

### 5. Download Model Weights (Manual Installation Only)

**Only needed if using Option B above**

1. Visit [Depth Anything v2 Hugging Face](https://huggingface.co/depth-anything/Depth-Anything-V2-Small)
2. Download `depth_anything_v2_vits.pth` (Small model, ~100MB)
3. Place it in the `smart_vision/` directory
4. Or download other sizes:
   - `depth_anything_v2_vitb.pth` (Base, ~400MB) - better quality
   - `depth_anything_v2_vitl.pth` (Large, ~1.3GB) - best quality

#### YOLOv11 and FLAN-T5 (Automatic)

These will download automatically on first run:
- YOLOv11n (~6MB) - downloaded by Ultralytics
- FLAN-T5 small (~300MB) - downloaded by Transformers

### 6. Configure Camera

Edit `config.py`:

```python
# For webcam
CAMERA_SOURCE = 0

# For DroidCam (mobile camera)
CAMERA_SOURCE = "http://192.168.1.10:4747/video"  # Replace with your IP
```

#### DroidCam Setup (Optional - Use Phone as Camera)

1. **Install DroidCam on Phone**:
   - [Android](https://play.google.com/store/apps/details?id=com.dev47apps.droidcam)
   - [iOS](https://apps.apple.com/app/droidcam-webcam-obs-camera/id1510258102)

2. **Install DroidCam Client on PC**:
   - Download from [dev47apps.com](https://www.dev47apps.com/)

3. **Connect**:
   - Open DroidCam app on phone
   - Connect phone and PC to same WiFi
   - Note the IP address shown in app (e.g., `192.168.1.10:4747`)
   - Update `CAMERA_SOURCE` in `config.py`

### 7. Run the Application

```bash
# Method 1: Run as module
python -m smart_vision.main

# Method 2: Run directly
python main.py

# Method 3: Use run script
python run.py
```

#### Windows Quick Start

Double-click `run.bat` (if created) or run in PowerShell:
```powershell
python main.py
```

### 8. First Run

On first run, the application will:
1. Download YOLOv11 model (~6MB) - takes a few seconds
2. Download FLAN-T5 model (~300MB) - takes 1-2 minutes
3. Initialize all modules
4. Open camera and display window

Expected console output:
```
============================================================
🚀 Smart Vision Assistant Starting...
============================================================

📷 Connecting to camera: 0
✓ Camera initialized: 640x480
🔧 Initializing detector on cuda...
✓ YOLOv11 loaded: yolo11n.pt
✓ Depth Anything v2 loaded: depth_anything_v2_vits.pth
✓ Tesseract OCR initialized
🤖 Initializing AI processor on cuda...
✓ FLAN-T5 loaded: google/flan-t5-small
✓ Text-to-speech initialized

✓ Smart Vision Assistant ready!

Controls:
  'q' - Quit
  's' - Toggle speech
  'd' - Toggle depth visualization

▶️ Starting video stream... Press 'q' to quit.
```

### 9. Test the Application

1. **Object Detection Test**:
   - Point camera at common objects (keyboard, mouse, bottle, book)
   - Purple boxes should appear around detected objects
   - White 3D wireframes show depth estimation
   - AI speaks: "👁️ That looks like a keyboard at (320,240). Depth: 0.8m, facing forward."

2. **Text Recognition Test**:
   - Point camera at text (book cover, sign, screen)
   - Wait 2-3 seconds (OCR runs every 5th frame)
   - AI speaks: "🧠 Detected text: '...' 💬 Summary: ..."

3. **Performance Check**:
   - Watch FPS counter (top-right corner)
   - Should be 15-30 FPS depending on hardware
   - If <10 FPS, see optimization tips below

### 10. Keyboard Controls

- **`q`**: Quit application
- **`s`**: Toggle speech on/off
- **`d`**: Toggle depth visualization (colorful overlay)

## Troubleshooting

### Issue: ImportError for depth_anything_v2

**Solution**: Install Depth Anything v2 from GitHub
```bash
git clone https://github.com/DepthAnything/Depth-Anything-V2.git
cd Depth-Anything-V2
pip install -e .
```

### Issue: Tesseract not found

**Windows**: 
- Install from [here](https://github.com/UB-Mannheim/tesseract/wiki)
- Update `TESSERACT_PATH` in `config.py`

**macOS/Linux**:
```bash
# macOS
brew install tesseract

# Linux
sudo apt-get install tesseract-ocr
```

### Issue: No CUDA / GPU not detected

**Check CUDA**:
```python
import torch
print(torch.cuda.is_available())  # Should print True
```

**Install PyTorch with CUDA**:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Slow performance (<10 FPS)

**Optimize in config.py**:
```python
DETECTION_INTERVAL = 2  # Run detection every other frame
OCR_INTERVAL = 10       # Run OCR less frequently
YOLO_MAX_DETECTIONS = 1 # Only track best object
USE_GPU = True          # Ensure GPU is enabled
```

### Issue: Camera not working

**Try different camera indices**:
```python
CAMERA_SOURCE = 0  # Try 0, 1, 2, etc.
```

**For DroidCam**:
- Verify phone and PC on same WiFi
- Check IP address in DroidCam app
- Disable firewall temporarily for testing

### Issue: pyttsx3 errors on Linux

**Install espeak**:
```bash
sudo apt-get install espeak espeak-data libespeak-dev
```

## Performance Tips

### For Real-Time Performance:

1. **Use GPU** (NVIDIA with CUDA)
2. **Reduce intervals** in `config.py`
3. **Lower camera resolution**:
   ```python
   CAMERA_WIDTH = 640
   CAMERA_HEIGHT = 480
   ```
4. **Disable features**:
   ```python
   ENABLE_SPEECH = False  # Disable TTS
   ```

### For Better Accuracy:

1. **Use larger models**:
   - Depth: `depth_anything_v2_vitb.pth`
   - YOLO: `yolo11s.pt` or `yolo11m.pt`
   - FLAN: `google/flan-t5-base`
   
2. **Calibrate camera** for 3D accuracy
3. **Good lighting** for OCR
4. **Stable mounting** reduces motion blur

## Next Steps

- Customize object size priors in `config.py`
- Calibrate camera intrinsics for accurate 3D
- Add custom COCO classes
- Experiment with different models
- Build custom UI with your own visualizations

## Getting Help

Check the main README.md for:
- Architecture details
- Technical documentation
- API reference
- Advanced configuration

**Enjoy your Smart Vision Assistant! 🎥🤖**

