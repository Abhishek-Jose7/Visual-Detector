# Smart Vision Assistant - Usage Examples

This document provides practical examples of using the Smart Vision Assistant in different scenarios.

## Example 1: Object Detection

**Scenario**: Detecting everyday objects on your desk

### Setup
```python
# config.py
CAMERA_SOURCE = 0  # Use webcam
DETECTION_INTERVAL = 1  # Process every frame
ENABLE_SPEECH = True
```

### Expected Output

**Visual**:
- Purple 2D bounding boxes around objects
- White 3D wireframe showing depth
- Green depth arrow indicating distance

**Text Overlay**:
```
👁️ That looks like a keyboard at (320,180). Depth: 0.6m, facing forward.
```

**Audio** (spoken aloud):
```
That looks like a keyboard at 320, 180. Depth: 0.6 meters, facing forward.
```

### Objects Detected (COCO Classes)

Common desk objects:
- keyboard, mouse, laptop, cell phone
- cup, bottle, book
- scissors, remote, clock

---

## Example 2: Text Recognition and Summarization

**Scenario**: Reading text from a book or document

### Setup
```python
# config.py
OCR_INTERVAL = 5  # Process OCR every 5th frame (slower but accurate)
ENABLE_SPEECH = True
```

### Test Cases

#### Book Cover
Point camera at a book cover with text:
```
Machine Learning: A Probabilistic Perspective
by Kevin Murphy
```

**Output**:
```
🧠 Text: 'Machine Learning: A Probabilistic...'
💬 A book about machine learning from a probabilistic viewpoint.
```

#### Paragraph
Point camera at a paragraph of text:
```
Deep learning is a subset of machine learning that uses
neural networks with multiple layers. These networks can
learn hierarchical representations of data.
```

**Output**:
```
🧠 Text: 'Deep learning is a subset of...'
💬 Deep learning uses multi-layer neural networks to learn data representations.
```

---

## Example 3: Question Answering

**Scenario**: Display a question on screen and get an answer

### Test Questions

#### Simple Question
Display on screen:
```
What is the capital of France?
```

**Output**:
```
🤔 Question: 'What is the capital of France?'
💡 Paris
```

#### Technical Question
Display on screen:
```
What is YOLO?
```

**Output**:
```
🤔 Question: 'What is YOLO?'
💡 You Only Look Once, an object detection algorithm
```

---

## Example 4: Combined Detection (Objects + Text)

**Scenario**: Detecting both objects and text in the same frame

### Setup
Point camera at your desk with a book and keyboard visible.

**Output**:
```
👁️ That looks like a keyboard at (280,200). Depth: 0.7m, facing forward.
🧠 Text: 'Python Programming...' 💬 A guide to Python.
```

The system prioritizes object detection first, then adds text information.

---

## Example 5: 3D Depth Visualization

**Scenario**: Visualizing depth map overlay

### Controls
1. Run the application: `python main.py`
2. Press `d` to toggle depth visualization
3. Objects closer to camera appear warmer (red/yellow)
4. Objects farther away appear cooler (blue/purple)

### Depth Information

**Purple box** (2D detection):
- Shows object boundaries in image space

**White wireframe** (3D projection):
- Shows estimated 3D bounding box
- Corners projected back to 2D using camera model

**Green arrow** (depth indicator):
- Points from object center
- Length indicates relative distance

**Depth value**:
- Displayed in meters (approximate)
- Example: "2.1m" means ~2.1 meters from camera

---

## Example 6: DroidCam (Mobile Camera)

**Scenario**: Using your phone as a wireless camera

### Setup

1. **Install DroidCam on phone**:
   - Android: [Play Store](https://play.google.com/store/apps/details?id=com.dev47apps.droidcam)
   - iOS: [App Store](https://apps.apple.com/app/droidcam-webcam-obs-camera/id1510258102)

2. **Connect to WiFi**:
   - Ensure phone and PC are on same network
   - Open DroidCam app
   - Note the IP address (e.g., `192.168.1.10:4747`)

3. **Update config.py**:
```python
CAMERA_SOURCE = "http://192.168.1.10:4747/video"
```

4. **Run application**:
```bash
python main.py
```

### Use Cases

- **Portable setup**: Walk around with phone
- **Better camera**: Use phone's high-quality camera
- **Wireless**: No USB cable needed
- **Flexible angles**: Easy to position phone

---

## Example 7: Performance Optimization

**Scenario**: Running on slower hardware (laptop without GPU)

### Configuration for Speed

```python
# config.py - Performance Mode

# Reduce processing frequency
DETECTION_INTERVAL = 3  # Process every 3rd frame
OCR_INTERVAL = 15       # Process OCR every 15th frame

# Limit detections
YOLO_MAX_DETECTIONS = 1  # Only show best detection
YOLO_CONFIDENCE = 0.6    # Higher threshold = fewer detections

# Disable heavy features
ENABLE_SPEECH = False    # Turn off TTS

# Use CPU if needed
USE_GPU = False  # Set to True if you have CUDA
```

### Expected Performance
- **Before**: 5-8 FPS
- **After**: 15-20 FPS

---

## Example 8: High Accuracy Mode

**Scenario**: Maximum accuracy for research or demo purposes

### Configuration for Accuracy

```python
# config.py - Accuracy Mode

# Process every frame
DETECTION_INTERVAL = 1
OCR_INTERVAL = 3  # More frequent OCR

# Use better models (requires more downloads)
YOLO_MODEL = "yolo11m.pt"  # Medium model (better than nano)
DEPTH_MODEL = "depth_anything_v2_vitb.pth"  # Base model (better than small)
FLAN_MODEL = "google/flan-t5-base"  # Base model (better than small)

# Lower confidence threshold (more detections)
YOLO_CONFIDENCE = 0.3

# More detections
YOLO_MAX_DETECTIONS = 5

# GPU required
USE_GPU = True
```

### Trade-offs
- Better detection accuracy
- More detailed 3D estimation
- Better text summarization
- Slower processing (needs GPU)

---

## Example 9: Custom Object Sizes

**Scenario**: Improve 3D estimation for specific objects

### Calibrate Object Priors

Measure real-world dimensions of objects you frequently detect:

```python
# config.py
OBJECT_PRIORS = {
    # Format: (length, width, height) in meters
    
    # Measured my actual keyboard
    'keyboard': (0.45, 0.15, 0.025),  # 45cm x 15cm x 2.5cm
    
    # Measured my water bottle
    'bottle': (0.07, 0.07, 0.22),  # 7cm diameter, 22cm tall
    
    # My laptop
    'laptop': (0.38, 0.26, 0.02),  # 15" laptop dimensions
    
    # Add more objects...
}
```

This improves 3D bounding box accuracy for those specific objects.

---

## Example 10: Silent Mode (Visual Only)

**Scenario**: Use in quiet environment without audio

### Setup
```python
# config.py
ENABLE_SPEECH = False
```

Or press `s` during runtime to toggle speech.

### Use Cases
- Library or quiet workspace
- Recording video (avoid audio feedback)
- Focus on visual information
- Save CPU resources

---

## Keyboard Shortcuts Reference

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `s` | Toggle speech on/off |
| `d` | Toggle depth visualization |

---

## Common Issues and Solutions

### Issue: Low FPS

**Solution**: Increase intervals
```python
DETECTION_INTERVAL = 2
OCR_INTERVAL = 10
```

### Issue: No objects detected

**Solution**: 
- Lower confidence threshold: `YOLO_CONFIDENCE = 0.3`
- Better lighting
- Move objects closer to camera
- Check if objects are in COCO dataset

### Issue: OCR not reading text

**Solution**:
- Good lighting (no shadows)
- Clear, printed text (not handwriting)
- Hold camera steady
- Increase text size or move closer
- Clean camera lens

### Issue: Inaccurate 3D depth

**Solution**:
- Calibrate camera intrinsics
- Adjust `DEPTH_SCALE_FACTOR` in config
- Update object size priors
- Ensure depth model weights are downloaded

---

## Advanced: Camera Calibration

For accurate 3D estimation, calibrate your camera:

1. **Print checkerboard pattern**
2. **Capture 10-20 images** from different angles
3. **Use OpenCV calibration**:

```python
import cv2
import numpy as np

# Calibration code (simplified)
# See OpenCV documentation for full example
ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
    object_points, image_points, image_size, None, None
)

# Update config.py with calibrated values:
CAMERA_FX = mtx[0, 0]
CAMERA_FY = mtx[1, 1]
CAMERA_CX = mtx[0, 2]
CAMERA_CY = mtx[1, 2]
```

---

## Tips and Best Practices

1. **Lighting**: Good, even lighting improves all features
2. **Stability**: Mount camera or use tripod for best results
3. **Distance**: Objects 0.5-5 meters work best for 3D
4. **Angle**: Frontal view works better than extreme angles
5. **Background**: Plain backgrounds improve detection
6. **Speed**: Start with default settings, then optimize as needed

---

## Next Steps

- Experiment with different configurations
- Try various objects and scenes
- Calibrate your specific camera
- Integrate with other applications
- Build custom features on top of the framework

**Happy detecting! 🎥🤖**

