# Smart Vision Assistant - File Structure

Complete file structure and descriptions for the Smart Vision Assistant project.

## Directory Overview

```
smart_vision/
│
├── Core Application Files
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # Main entry point and application controller
│   ├── config.py                # Configuration settings
│   ├── detector.py              # YOLOv11 + Depth Anything v2 (2D/3D detection)
│   ├── text_reader.py           # Tesseract OCR (text extraction)
│   ├── ai_processor.py          # FLAN-T5 (natural language generation)
│   └── speaker.py               # pyttsx3 (text-to-speech)
│
├── Documentation
│   ├── README.md                # Main documentation and quick start
│   ├── SETUP_GUIDE.md           # Detailed installation instructions
│   ├── EXAMPLES.md              # Usage examples and scenarios
│   ├── PROJECT_OVERVIEW.md      # Technical architecture documentation
│   └── FILE_STRUCTURE.md        # This file
│
├── Dependencies
│   └── requirements.txt         # Python package dependencies
│
├── Utilities
│   ├── run.py                   # Quick run script (Python)
│   ├── run.bat                  # Quick run script (Windows batch)
│   ├── run.sh                   # Quick run script (Linux/macOS shell)
│   └── test_installation.py    # Installation verification tool
│
└── Model Files (to be downloaded)
    ├── yolo11n.pt              # YOLOv11 nano (auto-downloaded)
    ├── depth_anything_v2_vits.pth  # Depth model small (manual download)
    └── flan-t5-small/          # FLAN-T5 cached models (auto-downloaded)
```

## File Descriptions

### Core Application Files

#### `__init__.py` (94 bytes)
Package initialization file that makes `smart_vision` a proper Python module.
- Exports main entry point
- Defines version and metadata

#### `main.py` (~15 KB)
**Main application controller and entry point.**

**Key Classes**:
- `SmartVisionAssistant`: Main application class

**Responsibilities**:
- Video capture initialization with fallback
- Frame processing pipeline orchestration
- Module lazy loading
- Real-time visualization and overlays
- Keyboard input handling
- FPS tracking and performance monitoring
- Resource cleanup

**Entry Point**:
```bash
python main.py
```

#### `config.py` (~4 KB)
**Central configuration file for all settings.**

**Configuration Sections**:
1. **Camera Settings**: Source, resolution, FPS
2. **Processing Intervals**: Detection and OCR frequency
3. **Overlay Display**: Colors, fonts, timeouts
4. **3D Projection**: Camera intrinsics (fx, fy, cx, cy)
5. **Object Priors**: Real-world dimensions per COCO class
6. **Model Settings**: Model paths and parameters
7. **Performance**: GPU usage, timeouts

**Key Variables**:
- `CAMERA_SOURCE`: Camera index or URL
- `DETECTION_INTERVAL`: Process every N frames
- `OBJECT_PRIORS`: Dictionary of object sizes
- `CAMERA_FX`, `CAMERA_FY`, `CAMERA_CX`, `CAMERA_CY`: Intrinsics

#### `detector.py` (~12 KB)
**2D object detection and 3D estimation module.**

**Key Classes**:
- `HybridDetector`: Combines YOLOv11 and Depth Anything v2

**Responsibilities**:
- Load and initialize YOLOv11 model
- Load and initialize Depth Anything v2 model
- Perform 2D object detection (80 COCO classes)
- Estimate monocular depth maps
- Extract depth at object locations
- Project 3D bounding boxes
- Draw 2D purple boxes and 3D wireframes

**Key Methods**:
- `detect_2d_objects()`: YOLO inference
- `estimate_depth()`: Depth map generation
- `estimate_3d_box()`: 3D box projection
- `draw_2d_boxes()`: Purple bbox visualization
- `draw_3d_boxes()`: 3D wireframe visualization
- `process_frame()`: Full 2D/3D pipeline

**Algorithms**:
- Camera back-projection for 3D positioning
- OpenCV `cv2.projectPoints()` for 2D projection
- Median depth extraction for robustness

#### `text_reader.py` (~5 KB)
**OCR text extraction module.**

**Key Classes**:
- `TextReader`: Tesseract-based OCR processor

**Responsibilities**:
- Initialize Tesseract engine
- Preprocess frames for better OCR accuracy
- Extract text from video frames
- Classify text type (question/paragraph/short)
- Filter meaningful text

**Preprocessing Pipeline**:
1. Grayscale conversion
2. Bilateral filtering (noise reduction)
3. Adaptive thresholding (contrast)
4. Morphological operations (cleanup)

**Key Methods**:
- `preprocess_for_ocr()`: Frame preprocessing
- `extract_text()`: Tesseract OCR
- `classify_text_type()`: Type classification
- `read_frame()`: Full pipeline

#### `ai_processor.py` (~8 KB)
**Natural language generation module.**

**Key Classes**:
- `AIProcessor`: FLAN-T5-based NLG processor

**Responsibilities**:
- Load and initialize FLAN-T5 model
- Generate natural object descriptions with 3D info
- Summarize extracted text
- Answer detected questions
- Combine multiple information sources

**Response Templates**:
- Object: "👁️ That looks like a [object] at ([x],[y]). Depth: [Z]m, oriented [pose]."
- Question: "🤔 Question: '[text]' 💡 [answer]"
- Paragraph: "🧠 Text: '[snippet]' 💬 [summary]"

**Key Methods**:
- `generate_object_response()`: Object descriptions
- `summarize_text()`: Text summarization
- `answer_question()`: Question answering
- `generate_combined_response()`: Multi-source responses

#### `speaker.py` (~5 KB)
**Text-to-speech module.**

**Key Classes**:
- `Speaker`: pyttsx3-based TTS engine

**Responsibilities**:
- Initialize pyttsx3 engine
- Non-blocking speech queue management
- Clean text for better pronunciation
- Background thread for audio output

**Features**:
- Queue size management (prevent overflow)
- Emoji removal for speech
- Unit conversions (m→meters, °→degrees)
- Thread-safe operations

**Key Methods**:
- `speak()`: Queue text (non-blocking)
- `_speech_worker()`: Background thread
- `_clean_text_for_speech()`: Text preprocessing

### Documentation Files

#### `README.md` (~12 KB)
**Main documentation and quick start guide.**

**Contents**:
- Feature overview
- Installation instructions
- Configuration guide
- Usage examples
- DroidCam setup
- Performance tuning
- Troubleshooting
- Architecture overview

**Audience**: First-time users, quick reference

#### `SETUP_GUIDE.md` (~10 KB)
**Detailed step-by-step installation guide.**

**Contents**:
- System requirements
- Platform-specific installation (Windows/macOS/Linux)
- Dependency installation
- Model download instructions
- DroidCam detailed setup
- First run guide
- Verification steps
- Common installation issues

**Audience**: Users setting up for the first time

#### `EXAMPLES.md` (~8 KB)
**Practical usage examples and scenarios.**

**Contents**:
- 10 example scenarios
- Configuration examples
- Expected outputs
- Use case demonstrations
- Performance optimization examples
- Troubleshooting by scenario

**Audience**: Users learning features, reference guide

#### `PROJECT_OVERVIEW.md` (~12 KB)
**Technical architecture and implementation details.**

**Contents**:
- System architecture diagrams
- Module breakdown
- Data flow documentation
- Performance characteristics
- Model details
- Code quality standards
- Extension points
- Future enhancements

**Audience**: Developers, contributors, researchers

#### `FILE_STRUCTURE.md` (This file)
**Complete file structure documentation.**

**Contents**:
- Directory tree
- File descriptions
- File sizes and purposes
- Quick reference

**Audience**: Developers navigating the codebase

### Dependency Files

#### `requirements.txt` (~600 bytes)
**Python package dependencies.**

**Core Dependencies**:
- `opencv-python>=4.8.0`: Computer vision
- `torch>=2.0.0`: Deep learning framework
- `ultralytics>=8.0.0`: YOLOv11
- `transformers>=4.30.0`: FLAN-T5
- `pytesseract>=0.3.10`: OCR
- `pyttsx3>=2.90`: TTS
- `timm>=0.9.0`: Vision transformers (for Depth Anything)

**Installation**:
```bash
pip install -r requirements.txt
```

### Utility Files

#### `run.py` (~200 bytes)
**Python quick start script.**

Simple wrapper that imports and runs `main()`.

**Usage**:
```bash
python run.py
```

#### `run.bat` (~400 bytes)
**Windows batch quick start script.**

Windows batch file with error checking.

**Usage**:
- Double-click in File Explorer
- Or run in Command Prompt

#### `run.sh` (~300 bytes)
**Linux/macOS shell quick start script.**

Bash script with error checking.

**Usage**:
```bash
chmod +x run.sh
./run.sh
```

#### `test_installation.py` (~4 KB)
**Installation verification and diagnostic tool.**

**Features**:
- Check Python version
- Test all dependencies
- Verify Tesseract installation
- Check GPU/CUDA availability
- Test model file presence
- Provide diagnostic output

**Usage**:
```bash
python test_installation.py
```

**Output**:
```
============================================================
Smart Vision Assistant - Installation Verification
============================================================

1. Python Version:
  ✓ Python 3.10.0

2. Core Dependencies:
  ✓ opencv-python
  ✓ numpy
  ✓ torch
  ...

============================================================
✓ Installation verification PASSED!
============================================================
```

## Model Files (Not Included)

These files need to be downloaded separately:

### `yolo11n.pt` (~6 MB)
**YOLOv11 nano model weights.**

- **Auto-downloaded** on first run by Ultralytics
- **Location**: User cache or working directory
- **Purpose**: Object detection

### `depth_anything_v2_vits.pth` (~100 MB)
**Depth Anything v2 small model weights.**

- **Manual download** required
- **Source**: [GitHub Releases](https://github.com/DepthAnything/Depth-Anything-V2/releases)
- **Location**: `smart_vision/` directory
- **Purpose**: Monocular depth estimation

**Alternatives**:
- `depth_anything_v2_vitb.pth` (~400 MB) - Better quality
- `depth_anything_v2_vitl.pth` (~1.3 GB) - Best quality

### `flan-t5-small/` (~300 MB)
**FLAN-T5 small model cache.**

- **Auto-downloaded** on first run by Transformers
- **Location**: Hugging Face cache (`~/.cache/huggingface/`)
- **Purpose**: Natural language generation

## File Size Summary

| Category | Files | Total Size |
|----------|-------|------------|
| Python code | 7 | ~60 KB |
| Documentation | 5 | ~50 KB |
| Utilities | 4 | ~5 KB |
| **Total (included)** | **16** | **~115 KB** |
| Models (downloaded) | 3 | ~400 MB |
| **Total (with models)** | **19** | **~400 MB** |

## Quick Reference

### To Run the Application
```bash
python main.py
# or
python -m smart_vision.main
```

### To Test Installation
```bash
python test_installation.py
```

### To Modify Settings
Edit `config.py`

### To Add Custom Objects
Update `OBJECT_PRIORS` in `config.py`

### To Extend Functionality
1. Create new module: `smart_vision/my_module.py`
2. Import in `main.py`
3. Integrate in `process_frame()` method

---

**Project Version**: 1.0.0  
**Last Updated**: October 2024  
**Total Files**: 16 (code + docs)  
**Total Lines of Code**: ~2,000

