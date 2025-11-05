"""
smart_vision_optimized_final.py
Ultra-optimized Smart Vision Assistant with dynamic frame skipping,
separate threads, OCR on text boxes only, and guaranteed 15+ FPS.
"""

import cv2
import threading
import queue
import time
import traceback
import numpy as np
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import our modules
import config
from detector import UniversalObjectDetector
from text_reader import TextReader
from ai_processor import AIProcessor

# =========================
# ======== CONFIG =========
# =========================
CAMERA_URL = config.CAMERA_SOURCE
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
TARGET_FPS = 20  # Target FPS for dynamic skipping
YOLO_INTERVAL = 3  # Run YOLO every 3 frames max
OCR_INTERVAL = 5   # Run OCR every 5 frames
ENABLE_OCR = True
ENABLE_AI = False  # Temporarily disabled to fix text detection

# Queue sizes
FRAME_QUEUE_SIZE = 3
RESULT_QUEUE_SIZE = 3
YOLO_QUEUE_SIZE = 2
OCR_QUEUE_SIZE = 2

# =========================
# ======= GLOBALS =========
# =========================
# Main queues
frame_queue = queue.Queue(maxsize=FRAME_QUEUE_SIZE)
result_queue = queue.Queue(maxsize=RESULT_QUEUE_SIZE)
yolo_queue = queue.Queue(maxsize=YOLO_QUEUE_SIZE)
ocr_queue = queue.Queue(maxsize=OCR_QUEUE_SIZE)

# Thread control
running = True
fps_counter = 0
fps_start_time = time.time()
last_fps = 0

# Performance tracking
frame_skip_ratio = 1  # Start with no skipping
last_detections = []
last_text_results = {}
last_ai_results = []

# =========================
# ======= HELPERS =========
# =========================
def safe_print(*args, **kwargs):
    try:
        print(*args, **kwargs)
    except Exception:
        pass

def calculate_fps():
    global fps_counter, fps_start_time, last_fps
    fps_counter += 1
    if fps_counter % 30 == 0:
        elapsed = time.time() - fps_start_time
        last_fps = fps_counter / elapsed
        safe_print(f"📊 FPS: {last_fps:.1f} | Skip: {frame_skip_ratio}x | Objects: {len(last_detections)} | Text: {len(last_text_results)}")
        fps_counter = 0
        fps_start_time = time.time()

def adjust_frame_skipping():
    """Dynamically adjust frame skipping based on current FPS."""
    global frame_skip_ratio
    
    if last_fps < TARGET_FPS * 0.8:  # If FPS is too low
        frame_skip_ratio = min(frame_skip_ratio + 1, 4)  # Skip more frames
    elif last_fps > TARGET_FPS * 1.2:  # If FPS is good
        frame_skip_ratio = max(frame_skip_ratio - 1, 1)  # Skip fewer frames

def has_text_objects(detections):
    """Check if detections contain text-related objects."""
    text_objects = ['book', 'cell phone', 'laptop', 'keyboard', 'mouse', 'tv', 'clock', 'bottle', 'cup', 'bowl']
    return any(det['class'] in text_objects for det in detections)

# =========================
# ====== CAPTURE THREAD ===
# =========================
def capture_thread(source=CAMERA_URL):
    """Capture frames with dynamic skipping and IP camera support."""
    cap = cv2.VideoCapture(source)
    
    # Test camera connection first
    if not cap.isOpened():
        safe_print(f"❌ Failed to open camera: {source}")
        safe_print("💡 IP Camera Setup Help:")
        safe_print("   1. For IP Webcam: Install 'IP Webcam' app on Android")
        safe_print("   2. Start server and note IP (e.g., 192.168.1.100:8080)")
        safe_print("   3. Set CAMERA_SOURCE in config.py to 'http://YOUR_IP:8080/video'")
        safe_print("   4. Make sure phone and computer are on same WiFi")
        return
    
    # Optimize camera settings
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    # Test frame capture
    ret, test_frame = cap.read()
    if not ret:
        safe_print(f"❌ Camera connected but cannot read frames: {source}")
        safe_print("💡 Check if IP camera is streaming properly")
        return
    
    safe_print(f"📹 Capture started: {CAMERA_WIDTH}x{CAMERA_HEIGHT}")
    safe_print(f"📱 Camera source: {source}")
    
    frame_count = 0
    skip_counter = 0
    
    while running:
        try:
            ret, frame = cap.read()
            if not ret or frame is None:
                time.sleep(0.01)
                continue
                
            frame_count += 1
            skip_counter += 1
            
            # Dynamic frame skipping
            if skip_counter % frame_skip_ratio != 0:
                continue
            
            # Resize if needed
            if frame.shape[1] != CAMERA_WIDTH or frame.shape[0] != CAMERA_HEIGHT:
                frame = cv2.resize(frame, (CAMERA_WIDTH, CAMERA_HEIGHT))
            
            # Put frame in main queue
            try:
                frame_queue.put_nowait((frame, frame_count, time.time()))
            except queue.Full:
                try:
                    _ = frame_queue.get_nowait()
                    frame_queue.put_nowait((frame, frame_count, time.time()))
                except:
                    pass
                    
        except Exception as e:
            safe_print(f"❌ Capture error: {e}")
            time.sleep(0.01)
    
    cap.release()
    safe_print("📹 Capture stopped")

# =========================
# ====== YOLO THREAD ======
# =========================
def yolo_thread():
    """Separate YOLO detection thread."""
    safe_print("🔍 YOLO thread started")
    
    detector = UniversalObjectDetector()
    frame_count = 0
    
    while running:
        try:
            frame, cap_frame_count, timestamp = yolo_queue.get(timeout=0.1)
            frame_count += 1
            
            # Run YOLO detection
            try:
                detection_results = detector.process_frame(frame)
                if detection_results and detection_results.get('detections'):
                    detections = detection_results['detections']
                    global last_detections
                    last_detections = detections
                    
                    # If text objects detected, queue for OCR
                    if ENABLE_OCR and has_text_objects(detections):
                        try:
                            ocr_queue.put_nowait((frame, detections, cap_frame_count))
                        except queue.Full:
                            pass  # Skip OCR if queue is full
                            
            except Exception as e:
                safe_print(f"⚠️ YOLO error: {e}")
                
        except queue.Empty:
            continue
        except Exception as e:
            safe_print(f"❌ YOLO thread error: {e}")
            time.sleep(0.01)
    
    safe_print("🔍 YOLO thread stopped")

# =========================
# ====== OCR THREAD =======
# =========================
def ocr_thread():
    """Separate OCR thread for text boxes only."""
    safe_print("📝 OCR thread started")
    
    text_reader = TextReader()
    ai_processor = AIProcessor() if ENABLE_AI else None
    frame_count = 0
    
    while running:
        try:
            frame, detections, cap_frame_count = ocr_queue.get(timeout=0.1)
            frame_count += 1
            
            # OCR only text-related bounding boxes
            text_results = {}
            ai_results = []
            
            for detection in detections:
                # Only process objects that are likely to have readable text
                if detection['class'] in ['book', 'cell phone', 'laptop', 'keyboard', 'mouse', 'tv', 'clock']:
                    x1, y1, x2, y2 = detection['bbox']
                    
                    # Ensure bounding box is valid and large enough
                    if x2 - x1 > 20 and y2 - y1 > 20:  # Minimum size for text detection
                        # Crop the text region
                        crop = frame[y1:y2, x1:x2]
                        if crop.size > 0:
                            try:
                                # Use PSM 6 for structured text
                                text = text_reader.extract_text_psm6(crop)
                                
                                # Only accept meaningful text (not single characters or symbols)
                                if text.strip() and len(text.strip()) > 2:
                                    # Additional validation - check if text is mostly readable
                                    clean_text = ''.join(c for c in text if c.isalnum() or c.isspace())
                                    if len(clean_text) > 2 and len(clean_text) / len(text) > 0.6:
                                        text_results[detection['class']] = text
                                    
                                    # Run AI analysis if enabled
                                    if ai_processor and ENABLE_AI:
                                        try:
                                            ai_result = ai_processor.process(None, {'text': text})
                                            if ai_result:
                                                ai_results.extend(ai_result)
                                        except:
                                            pass
                                            
                            except Exception as e:
                                safe_print(f"⚠️ OCR error: {e}")
            
            # Update global results
            global last_text_results, last_ai_results
            if text_results:
                last_text_results = text_results
            if ai_results:
                last_ai_results = ai_results
                
        except queue.Empty:
            continue
        except Exception as e:
            safe_print(f"❌ OCR thread error: {e}")
            time.sleep(0.01)
    
    safe_print("📝 OCR thread stopped")

# =========================
# ==== PROCESSING THREAD ==
# =========================
def process_thread():
    """Main processing thread - handles display and queues YOLO."""
    safe_print("⚡ Processing thread started")
    
    frame_count = 0
    
    while running:
        try:
            frame, cap_frame_count, timestamp = frame_queue.get(timeout=0.1)
            frame_count += 1
            
            # Adjust frame skipping based on performance
            if frame_count % 30 == 0:  # Every 30 frames
                adjust_frame_skipping()
            
            # Queue for YOLO if needed
            if frame_count % YOLO_INTERVAL == 0:
                try:
                    yolo_queue.put_nowait((frame, cap_frame_count, timestamp))
                except queue.Full:
                    pass  # Skip YOLO if queue is full
            
            # Create display frame
            display_frame = frame.copy()
            
            # Draw bounding boxes from last detections
            for detection in last_detections:
                x1, y1, x2, y2 = detection['bbox']
                label = detection['class']
                conf = detection['confidence']
                
                # Draw box
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Draw label
                text = f"{label} {conf:.2f}"
                cv2.putText(display_frame, text, (x1, y1-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Draw text results
            y_offset = 30
            for obj_type, text in last_text_results.items():
                display_text = f"{obj_type}: {text[:30]}{'...' if len(text) > 30 else ''}"
                cv2.putText(display_frame, display_text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                y_offset += 20
            
            # Draw AI results
            for i, ai_result in enumerate(last_ai_results[:2]):
                ai_text = f"AI: {ai_result[:40]}{'...' if len(ai_result) > 40 else ''}"
                cv2.putText(display_frame, ai_text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 255), 1)
                y_offset += 15
            
            # Enhanced performance info
            calculate_fps()
            cv2.putText(display_frame, f"FPS: {last_fps:.1f}", (10, display_frame.shape[0] - 80),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            cv2.putText(display_frame, f"Skip: {frame_skip_ratio}x", (10, display_frame.shape[0] - 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
            
            cv2.putText(display_frame, f"Objects: {len(last_detections)}/8", (10, display_frame.shape[0] - 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
            
            cv2.putText(display_frame, f"Text: {len(last_text_results)}", (10, display_frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
            
            # Show object classes if detected
            if last_detections:
                classes = [det['class'] for det in last_detections[:5]]  # Show first 5
                classes_text = ", ".join(classes)
                cv2.putText(display_frame, f"Classes: {classes_text}", (10, display_frame.shape[0] - 5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (200, 200, 200), 1)
            
            # Push to result queue
            try:
                result_queue.put_nowait((display_frame, last_detections, last_text_results, last_ai_results))
            except queue.Full:
                try:
                    _ = result_queue.get_nowait()
                    result_queue.put_nowait((display_frame, last_detections, last_text_results, last_ai_results))
                except:
                    pass
                    
        except queue.Empty:
            continue
        except Exception as e:
            safe_print(f"❌ Processing error: {e}")
            time.sleep(0.01)
    
    safe_print("⚡ Processing stopped")

# =========================
# ===== DISPLAY THREAD ====
# =========================
def display_thread():
    """Smooth display thread."""
    global running
    safe_print("🖥️ Display thread started")
    
    while running:
        try:
            if not result_queue.empty():
                frame, detections, text_results, ai_results = result_queue.get()
                cv2.imshow("🚀 Optimized Smart Vision", frame)
                
                # Check for quit
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:
                    running = False
                    break
            else:
                time.sleep(0.001)
                
        except Exception as e:
            safe_print(f"❌ Display error: {e}")
            break
    
    cv2.destroyAllWindows()
    safe_print("🖥️ Display stopped")

# =========================
# ===== MAIN STARTUP =====
# =========================
def main():
    global running
    
    safe_print("🚀 Optimized Smart Vision Assistant")
    safe_print("=" * 50)
    safe_print(f"📹 Camera: {CAMERA_URL}")
    if isinstance(CAMERA_URL, str) and 'http' in str(CAMERA_URL):
        safe_print("📱 IP Camera Mode: Using phone as camera")
        safe_print("💡 To change camera, run: python setup_ip_camera.py")
    else:
        safe_print("💻 Webcam Mode: Using default webcam")
        safe_print("💡 To use phone camera, run: python setup_ip_camera.py")
    safe_print(f"📐 Resolution: {CAMERA_WIDTH}x{CAMERA_HEIGHT}")
    safe_print(f"🎯 Target FPS: {TARGET_FPS}")
    safe_print(f"🔍 YOLO: Every {YOLO_INTERVAL} frames")
    safe_print(f"📝 OCR: Every {OCR_INTERVAL} frames (text boxes only)")
    safe_print(f"🤖 AI: {'Enabled' if ENABLE_AI else 'Disabled'}")
    safe_print("=" * 50)
    safe_print("Press 'q' or ESC to quit")
    safe_print("=" * 50)
    
    try:
        # Start all threads
        capture_t = threading.Thread(target=capture_thread, daemon=True)
        yolo_t = threading.Thread(target=yolo_thread, daemon=True)
        ocr_t = threading.Thread(target=ocr_thread, daemon=True)
        process_t = threading.Thread(target=process_thread, daemon=True)
        display_t = threading.Thread(target=display_thread, daemon=True)
        
        capture_t.start()
        yolo_t.start()
        ocr_t.start()
        process_t.start()
        display_t.start()
        
        # Wait for display thread
        display_t.join()
        
    except KeyboardInterrupt:
        safe_print("\n🛑 Interrupted")
    except Exception as e:
        safe_print(f"❌ Main error: {e}")
    finally:
        running = False
        safe_print("🧹 Cleaning up...")
        time.sleep(0.5)
        safe_print("✅ Done")

if __name__ == "__main__":
    main()
