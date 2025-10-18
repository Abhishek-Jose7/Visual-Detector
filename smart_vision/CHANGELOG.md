# Changelog

All notable changes to the Smart Vision Assistant project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-10-15

### Added - Initial Release

#### Core Features
- **2D Object Detection**: YOLOv11 nano for real-time object detection (80 COCO classes)
- **3D Depth Estimation**: Depth Anything v2 for monocular depth maps
- **3D Bounding Boxes**: Projected 3D wireframe visualization from 2D detections + depth
- **OCR**: Tesseract-based text extraction from video frames
- **AI Processing**: FLAN-T5 for natural language responses, summarization, and Q&A
- **Text-to-Speech**: pyttsx3 for audio feedback
- **Real-time Visualization**: Purple 2D boxes, white 3D wireframes, text overlays

#### Modules
- `main.py`: Application controller and entry point
- `config.py`: Centralized configuration management
- `detector.py`: Hybrid 2D/3D object detector
- `text_reader.py`: OCR text extraction
- `ai_processor.py`: Natural language generation
- `speaker.py`: Non-blocking text-to-speech

#### Documentation
- `README.md`: Main documentation and quick start
- `SETUP_GUIDE.md`: Detailed installation instructions
- `EXAMPLES.md`: Usage examples and scenarios
- `PROJECT_OVERVIEW.md`: Technical architecture
- `FILE_STRUCTURE.md`: Complete file structure reference

#### Utilities
- `test_installation.py`: Installation verification tool
- `run.py`, `run.bat`, `run.sh`: Quick start scripts

#### Performance
- Real-time processing: 15-20 FPS on GPU
- Optimized frame skipping for heavy operations
- Non-blocking TTS with threading
- GPU acceleration support

#### Camera Support
- Webcam (cv2.VideoCapture)
- DroidCam (mobile camera over WiFi)
- Automatic fallback mechanism

#### Visualization
- 2D purple bounding boxes with labels
- 3D white wireframe projections
- Green depth indicators
- Semi-transparent text overlays with emoji prefixes
- Optional depth map visualization (toggle with 'd')
- FPS counter and status display

#### Controls
- 'q': Quit application
- 's': Toggle speech on/off
- 'd': Toggle depth visualization

### Configuration Options
- Camera settings (source, resolution, FPS)
- Processing intervals (detection, OCR)
- Model parameters (confidence, max detections)
- 3D projection settings (camera intrinsics, object priors)
- Performance tuning (GPU, timeouts)
- Display customization (colors, fonts)

### Supported Platforms
- Windows 10/11 (fully tested)
- Linux (Ubuntu 20.04+, tested)
- macOS (Big Sur+, limited testing)

### Dependencies
- Python 3.8+
- OpenCV, NumPy
- PyTorch, torchvision
- Ultralytics (YOLOv11)
- Depth Anything v2
- Transformers (FLAN-T5)
- pytesseract
- pyttsx3
- timm

### Known Limitations
- Depth accuracy depends on scene characteristics
- OCR works best with printed text
- 3D pose estimation is simplified (frontal assumption)
- Single camera (monocular) depth estimation
- Requires manual Depth Anything v2 model download

### Future Enhancements
See PROJECT_OVERVIEW.md for planned features and research directions.

---

## Version History

- **v1.0.0** (2024-10-15): Initial release

---

For detailed changes in future versions, see the commit history or release notes.

