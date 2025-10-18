"""
Smart Vision Assistant

A real-time video processing application combining:
- YOLOv11 for 2D object detection
- Depth Anything v2 for monocular depth estimation
- 3D bounding box projection
- Tesseract OCR for text extraction
- FLAN-T5 for natural language generation
- pyttsx3 for text-to-speech

Usage:
    python -m smart_vision.main
"""

__version__ = "1.0.0"
__author__ = "Smart Vision Team"

from . import config
from .main import main

__all__ = ['main', 'config']

