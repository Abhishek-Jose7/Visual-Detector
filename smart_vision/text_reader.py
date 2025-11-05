"""
OCR text extraction module using Tesseract.

Extracts text from video frames and classifies content type (question, paragraph, etc.).
Includes preprocessing for better OCR accuracy.
"""

import sys
import os
# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import numpy as np
import pytesseract
import sys
import os
import re
import requests
from urllib.parse import urlparse

import config


class TextReader:
    """
    OCR-based text reader with preprocessing and classification.
    """
    
    def __init__(self):
        """Initialize Tesseract OCR and QR Code detector."""
        # Set Tesseract path on Windows
        if sys.platform == 'win32' and hasattr(config, 'TESSERACT_PATH'):
            if os.path.exists(config.TESSERACT_PATH):
                pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_PATH
                print(f"✓ Tesseract OCR initialized: {config.TESSERACT_PATH}")
            else:
                print(f"⚠️ Tesseract not found at {config.TESSERACT_PATH}")
                print("   Download from: https://github.com/UB-Mannheim/tesseract/wiki")

        # Initialize QR code detector
        self.qr_detector = cv2.QRCodeDetector()
        print("✓ QR Code detector initialized")
    
    def preprocess_for_ocr(self, frame):
        """
        Lightning-fast preprocessing for OCR on cards/objects.

        Args:
            frame: Input BGR image

        Returns:
            Preprocessed grayscale image
        """
        # Convert to grayscale (fastest method)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Minimal noise reduction for speed
        denoised = cv2.GaussianBlur(gray, (1, 1), 0)

        return denoised
    
    def extract_text(self, frame):
        """
        Extract text from frame using Tesseract OCR with memory leak prevention.
        
        Args:
            frame: Input BGR image
            
        Returns:
            Extracted text as string (cleaned)
        """
        try:
            # Preprocess
            processed = self.preprocess_for_ocr(frame)
            
            # Configure Tesseract to prevent memory leaks
            # Use OEM 1 (LSTM only) and PSM 6 (uniform block of text)
            # This combination is more stable and less prone to memory leaks
            custom_config = r'--oem 1 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789- '
            
            # Extract text with timeout to prevent hanging
            text = pytesseract.image_to_string(processed, config=custom_config, timeout=2)
            
            # Fast text cleaning
            text = text.strip()
            text = ' '.join(text.split())  # Normalize whitespace

            # Simple ASCII filtering
            text = ''.join(c for c in text if ord(c) < 128)

            # Basic cleaning for common OCR errors
            text = text.replace('?', '').replace('|', '').replace('_', '')

            return text
            
        except Exception as e:
            # Suppress memory leak warnings
            if "LEAK" not in str(e) and "ObjectCache" not in str(e):
                print(f"⚠️ OCR failed: {e}")
            return ""

    def extract_text_psm6(self, frame):
        """
        Extract text using PSM 6 mode for structured text (optimized for text boxes).
        
        Args:
            frame: Input BGR image (cropped text region)
            
        Returns:
            Extracted text as string (cleaned)
        """
        try:
            # Preprocess for text boxes
            processed = self.preprocess_for_ocr(frame)
            
            # Use PSM 6 for structured text (uniform block of text)
            # This is optimal for text boxes from YOLO detections
            custom_config = r'--oem 1 --psm 6'
            
            # Extract text with timeout
            text = pytesseract.image_to_string(processed, config=custom_config, timeout=1)
            
            # Clean text
            text = text.strip()
            text = ' '.join(text.split())
            text = ''.join(c for c in text if ord(c) < 128)
            text = text.replace('?', '').replace('|', '').replace('_', '')
            
            # Only return text if it's meaningful
            if text and len(text) > 2:
                # Check if text contains mostly letters and numbers
                alpha_num_ratio = sum(c.isalnum() for c in text) / len(text) if text else 0
                if alpha_num_ratio > 0.5:  # At least 50% alphanumeric
                    return text
            
            return ""
            
        except Exception as e:
            # Suppress memory leak warnings
            if "LEAK" not in str(e) and "ObjectCache" not in str(e):
                pass  # Silent fail for text boxes
            return ""

    def detect_qr_code(self, frame):
        """
        Fast QR code detection and decoding.

        Args:
            frame: Input BGR image

        Returns:
            List of decoded QR code data
        """
        try:
            # Fast QR detection - try multiple methods for better success
            qr_codes = []

            # Method 1: Standard detection
            try:
                retval, decoded_info, points, straight_qrcode = self.qr_detector.detectAndDecodeMulti(frame)
                if retval and decoded_info:
                    for info in decoded_info:
                        if info and info.strip():
                            qr_codes.append(info.strip())
            except:
                pass

            # Method 2: Single QR code detection (faster for single codes)
            if not qr_codes:
                try:
                    data, bbox, _ = self.qr_detector.detectAndDecode(frame)
                    if data and data.strip():
                        qr_codes.append(data.strip())
                except:
                    pass

            return qr_codes

        except Exception as e:
            print(f"⚠️ QR detection failed: {e}")
            return []

    def analyze_web_content(self, qr_data_list, detected_text=""):
        """
        Lightning-fast analysis of QR codes and text.

        Args:
            qr_data_list: List of QR code data
            detected_text: Text detected via OCR

        Returns:
            Analysis results with explanations
        """
        results = []

        # Analyze QR codes (fast)
        for qr_data in qr_data_list:
            if qr_data:
                analysis = self._analyze_qr_content(qr_data)
                if analysis:
                    results.append(analysis)

        # Analyze detected text if no QR codes found (fast)
        if not results and detected_text.strip():
            analysis = self._analyze_text_content(detected_text)
            if analysis:
                results.append(analysis)

        return results

    def _analyze_qr_content(self, qr_data):
        """Analyze QR code content and provide smart explanation."""
        try:
            qr_lower = qr_data.lower().strip()

            # Check if it's a URL
            if qr_data.startswith(('http://', 'https://')):
                if 'minecraft' in qr_lower or 'mojang' in qr_lower:
                    return f"🎮 MINECRAFT OFFICIAL LINK: {qr_data} - This is an official Minecraft website or service."
                return f"🔗 WEBSITE QR CODE: {qr_data} - Scan to visit this webpage."

            # Minecraft redemption codes (like J23F6-GFHPP-CTJPQ-T73DG-RR7WZ)
            if len(qr_data) > 15 and '-' in qr_data and any(c.isdigit() for c in qr_data):
                return f"🎮 MINECRAFT REDEMPTION CODE: {qr_data} - This is a Minecraft game code for activation!"

            # Game store codes or gift cards
            if any(pattern in qr_lower for pattern in ['minecraft', 'game', 'code', 'gift', 'redeem']):
                return f"🎯 GAME CODE DETECTED: {qr_data} - This appears to be a game-related code or gift card."

            # Generic code pattern
            if '-' in qr_data and len(qr_data) > 10:
                return f"🔢 ACTIVATION CODE: {qr_data} - This looks like a software/game activation code."

            # Generic QR code content
            return f"📱 QR CODE CONTENT: {qr_data} - Contains: {qr_data[:50]}{'...' if len(qr_data) > 50 else ''}"

        except Exception as e:
            return f"❌ QR Analysis failed: {e}"

    def _analyze_text_content(self, text):
        """Lightning-fast text analysis for cards and objects."""
        try:
            text_lower = text.lower().strip()

            # Quick Minecraft detection
            if 'minecraft' in text_lower:
                return f"🎮 MINECRAFT: {text}"

            # Quick game card check
            if any(word in text_lower for word in ['card', 'code', 'redeem', 'gift']):
                return f"🎯 CARD/CODE: {text}"

            # Quick pattern check
            if '-' in text and len(text) > 10:
                return f"🔢 CODE: {text}"

            # Generic text
            if len(text.strip()) > 3:
                return f"📝 TEXT: {text}"

            return None

        except Exception as e:
            return None
    
    def classify_text_type(self, text):
        """
        Classify extracted text type.
        
        Args:
            text: Extracted text string
            
        Returns:
            String: 'question', 'paragraph', or 'short'
        """
        if not text or len(text) < 3:
            return 'short'
        
        # Check if it's a question (contains '?')
        if '?' in text:
            return 'question'
        
        # Check if it's a substantial paragraph (more than a few words)
        word_count = len(text.split())
        if word_count > 5:
            return 'paragraph'
        
        return 'short'
    
    def read_frame(self, frame):
        """
        Full OCR pipeline: extract and classify text.
        
        Args:
            frame: Input BGR image
            
        Returns:
            Dict with:
                'text': Extracted text,
                'type': Text type ('question', 'paragraph', 'short'),
                'word_count': Number of words
        """
        text = self.extract_text(frame)
        text_type = self.classify_text_type(text)
        word_count = len(text.split()) if text else 0
        
        return {
            'text': text,
            'type': text_type,
            'word_count': word_count
        }
    
    def should_process_text(self, text_result):
        """
        Determine if text result is significant enough to process.
        
        Args:
            text_result: Result dict from read_frame()
            
        Returns:
            Boolean
        """
        # Process if text is longer than 10 characters
        return len(text_result['text']) > 10


# Module-level instance (lazy initialization)
_reader = None


def get_text_reader():
    """Get or create the global text reader instance."""
    global _reader
    if _reader is None:
        _reader = TextReader()
    return _reader


def read_text_from_frame(frame):
    """
    Convenience function for OCR.
    
    Args:
        frame: Input BGR image
        
    Returns:
        Dict with text, type, and word_count
    """
    reader = get_text_reader()
    return reader.read_frame(frame)

