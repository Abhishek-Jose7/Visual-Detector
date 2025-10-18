"""
Universal multi-scale object detector and analyzer.

Detects and analyzes any object accurately regardless of size.
Combines 2D detection, text extraction, QR codes, and semantic understanding.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import numpy as np
import torch
from ultralytics import YOLO
import warnings
warnings.filterwarnings('ignore')

# Use OpenCV's built-in QR code detection for better reliability

import config


class UniversalObjectDetector:
    """
    Multi-scale object detector that handles objects of all sizes accurately.
    """
    
    def __init__(self):
        """Initialize detection models."""
        self.device = 'cuda' if config.USE_GPU and torch.cuda.is_available() else 'cpu'
        print(f"Initializing Universal Detector on {self.device}")

        # Load YOLOv11
        try:
            self.yolo = YOLO(config.YOLO_MODEL)
            print(f"YOLO loaded: {config.YOLO_MODEL}")
        except Exception as e:
            print(f"YOLO load failed: {e}")
            self.yolo = None

        # Initialize OpenCV QR code detector
        self.qr_detector = cv2.QRCodeDetector()
        print("✓ OpenCV QR Code detector initialized")

        self.camera_matrix = np.array([
            [config.CAMERA_FX, 0, config.CAMERA_CX],
            [0, config.CAMERA_FY, config.CAMERA_CY],
            [0, 0, 1]
        ], dtype=np.float32)

    def detect_objects_multiscale(self, frame):
        """
        Ultra-fast object detection with minimal processing.
        
        Args:
            frame: Input BGR image
            
        Returns:
            List of detections with normalized coordinates
        """
        if self.yolo is None:
            return []

        h, w = frame.shape[:2]
        
        # Resize frame to smaller size for faster detection
        target_size = 320  # Smaller size for speed
        scale = target_size / min(w, h)
        new_w, new_h = int(w * scale), int(h * scale)
        
        # Resize frame
        scaled = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Run detection with parameters for 5+ objects
        results = self.yolo(scaled, conf=0.3, verbose=False, imgsz=320, max_det=8)
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Scale back to original frame coordinates
                    x1, y1, x2, y2 = x1/scale, y1/scale, x2/scale, y2/scale
                    
                    # Clamp to frame bounds
                    x1, y1 = max(0, int(x1)), max(0, int(y1))
                    x2, y2 = min(w, int(x2)), min(h, int(y2))
                    
                    conf = box.conf[0].cpu().item()
                    cls_id = int(box.cls[0].cpu().item())
                    cls_name = self.yolo.names[cls_id]
                    
                    detections.append({
                        'class': cls_name,
                        'confidence': conf,
                        'bbox': (x1, y1, x2, y2),
                        'center': ((x1 + x2) // 2, (y1 + y2) // 2),
                        'area': (x2 - x1) * (y2 - y1),
                        'scale': scale
                    })
        
        # Sort by confidence and limit
        detections.sort(key=lambda x: x['confidence'], reverse=True)
        return detections[:config.YOLO_MAX_DETECTIONS]
    
    def _deduplicate_detections(self, detections):
        """Remove duplicate detections from multi-scale detection."""
        if not detections:
            return []

        unique = []
        used = set()

        for det in sorted(detections, key=lambda x: x['confidence'], reverse=True):
            is_duplicate = False

            for i, existing in enumerate(unique):
                # Check if centroids are close (within 30 pixels)
                dist = np.sqrt((det['center'][0] - existing['center'][0])**2 +
                              (det['center'][1] - existing['center'][1])**2)

                # Check if same class
                if dist < 30 and det['class'] == existing['class']:
                    is_duplicate = True
                    break

            if not is_duplicate:
                unique.append(det)

        return unique

    def extract_text_from_region(self, frame, bbox, aggressive=False):
        """
        Extract text from any region using adaptive preprocessing.

        Args:
            frame: Input BGR image
            bbox: (x1, y1, x2, y2)
            aggressive: Use more aggressive preprocessing

        Returns:
            Extracted text string
        """
        try:
            x1, y1, x2, y2 = bbox
            roi = frame[y1:y2, x1:x2]

            if roi.size == 0:
                return ""

            h, w = roi.shape[:2]

            # Adaptive upscaling based on region size
            if w < 100 or h < 80:
                scale = 4
                roi = cv2.resize(roi, (w*scale, h*scale),
                               interpolation=cv2.INTER_CUBIC)
            elif w < 300 or h < 200:
                scale = 2
                roi = cv2.resize(roi, (w*scale, h*scale),
                               interpolation=cv2.INTER_CUBIC)

            # Grayscale
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

            if aggressive:
                # Aggressive: CLAHE + binary thresholding
                clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
                enhanced = clahe.apply(gray)
                _, binary = cv2.threshold(enhanced, 0, 255,
                                         cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            else:
                # Standard: Gaussian blur + adaptive threshold
                denoised = cv2.GaussianBlur(gray, (3,3), 0)
                binary = cv2.adaptiveThreshold(denoised, 255,
                                              cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                              cv2.THRESH_BINARY, 11, 2)

            # Morphological operations
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2,2))
            binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

            # OCR with full character set
            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(binary, config=custom_config)

            # Clean
            text = text.strip()
            text = ' '.join(text.split())
            text = ''.join(c for c in text if ord(c) < 128)

            return text

        except Exception as e:
            return ""
    
    def detect_qr_codes(self, frame):
        """
        Detect QR codes using OpenCV's built-in detector.
        
        Args:
            frame: Input BGR image
            
        Returns:
            List of QR code dicts
        """
        try:
            # Use OpenCV's QR code detector (more reliable)
            data, bbox, _ = self.qr_detector.detectAndDecode(frame)

            if data and bbox is not None:
                x, y, w, h = bbox[0][0], bbox[0][1], bbox[0][2] - bbox[0][0], bbox[0][3] - bbox[0][1]

                return [{
                    'data': data,
                    'type': 'QRCODE',
                    'bbox': (int(x), int(y), int(x+w), int(y+h)),
                    'center': (int(x + w//2), int(y + h//2))
                }]

            return []
        except Exception as e:
            print(f"⚠️ QR detection failed: {e}")
            return []

    def extract_object_features(self, frame, detection):
        """
        Extract all relevant features from detected object.
        
        Args:
            frame: Input BGR image
            detection: Detection dict from detect_objects_multiscale
            
        Returns:
            Enhanced detection dict with extracted features
        """
        x1, y1, x2, y2 = detection['bbox']
        h, w = frame.shape[:2]

        # Expand bbox slightly for context
        expand = 10
        x1 = max(0, x1 - expand)
        y1 = max(0, y1 - expand)
        x2 = min(w, x2 + expand)
        y2 = min(h, y2 + expand)

        # Extract text with adaptive approach
        text_normal = self.extract_text_from_region(frame, (x1, y1, x2, y2),
                                                    aggressive=False)
        text_aggressive = ""

        # If text extraction failed or found little, try aggressive
        if len(text_normal) < 5:
            text_aggressive = self.extract_text_from_region(frame, (x1, y1, x2, y2),
                                                            aggressive=True)

        text = text_aggressive if len(text_aggressive) > len(text_normal) else text_normal

        # Check for QR codes within detection region
        qr_in_object = self.detect_qr_codes(frame[y1:y2, x1:x2])

        # Calculate size category
        size_pixels = (x2 - x1) * (y2 - y1)
        if size_pixels < 10000:
            size_category = "small"
        elif size_pixels < 50000:
            size_category = "medium"
        else:
            size_category = "large"
        
        return {
            **detection,
            'text': text,
            'qr': qr_in_object[0] if qr_in_object else None,
            'size_category': size_category,
            'has_text': len(text) > 0,
            'expanded_bbox': (x1, y1, x2, y2)
        }

    def process_frame(self, frame):
        """
        Complete detection and analysis pipeline.
        
        Args:
            frame: Input BGR image
            
        Returns:
            Dict with all detection information
        """
        # Multi-scale object detection
        detections = self.detect_objects_multiscale(frame)

        # Extract features for each detection
        enhanced = []
        for det in detections:
            enhanced.append(self.extract_object_features(frame, det))

        # QR codes in frame
        qr_codes = self.detect_qr_codes(frame)

        return {
            'detections': enhanced,
            'qr_codes': qr_codes,
            'frame_shape': frame.shape
        }

    def draw_detections(self, frame, results):
        """
        Visualize all detections with rich information.

        Args:
            frame: Input image (modified in-place)
            results: Output from process_frame()
        """
        # Draw object detections
        detections = results.get('detections', [])
        for i, det in enumerate(detections[:5]):
            x1, y1, x2, y2 = det['bbox']

            # Color by confidence
            conf = det['confidence']
            color = (0, int(255 * conf), int(255 * (1-conf)))

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

            # Rich label
            label = f"{det['class']} {conf:.2f}"
            if det.get('text'):
                label += f" | {det['text'][:15]}"
            if det.get('qr'):
                label += " [QR]"
            label += f" ({det['size_category']})"

            cv2.putText(frame, label, (x1, max(15, y1-5)),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        # Draw QR codes if present
        qr_codes = results.get('qr_codes', [])
        for qr in qr_codes:
            x1, y1, x2, y2 = qr['bbox']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, "QR", (x1, y1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)


# Module-level instance
_detector = None


def get_detector():
    """Get or create detector instance."""
    global _detector
    if _detector is None:
        _detector = UniversalObjectDetector()
    return _detector


def detect_all_objects(frame):
    """
    Convenience function for universal object detection.
    
    Args:
        frame: Input BGR image
        
    Returns:
        Comprehensive detection results
    """
    detector = get_detector()
    return detector.process_frame(frame)
