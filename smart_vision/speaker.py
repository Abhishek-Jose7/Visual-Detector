"""
Text-to-speech module using pyttsx3.

Provides non-blocking audio output for AI-generated responses.
Uses threading to avoid blocking the main video processing loop.
"""

import sys
import os
# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pyttsx3
import threading
import queue
import re

import config


class Speaker:
    """
    Non-blocking text-to-speech engine.
    
    Uses a background thread to speak responses without blocking video processing.
    """
    
    def __init__(self):
        """Initialize pyttsx3 TTS engine."""
        self.enabled = config.ENABLE_SPEECH
        self.engine = None
        self.speech_queue = queue.Queue()
        self.is_running = False
        
        if self.enabled:
            try:
                # Initialize TTS engine
                self.engine = pyttsx3.init()
                
                # Configure voice properties
                self.engine.setProperty('rate', 150)  # Speed (words per minute)
                self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
                
                # Start background thread
                self.is_running = True
                self.thread = threading.Thread(target=self._speech_worker, daemon=True)
                self.thread.start()
                
                print("✓ Text-to-speech initialized")
            except Exception as e:
                print(f"⚠️ TTS initialization failed: {e}")
                self.enabled = False
        else:
            print("ℹ️ Text-to-speech disabled")
    
    def _clean_text_for_speech(self, text):
        """
        Clean text for better TTS pronunciation.
        
        Args:
            text: Input text with emojis and formatting
            
        Returns:
            Cleaned text suitable for TTS
        """
        # Remove emojis (they don't speak well)
        text = re.sub(r'[^\w\s,.\?\!:;-]', '', text)
        
        # Replace common abbreviations
        replacements = {
            'Depth:': 'Depth',
            'm,': 'meters,',
            'm.': 'meters.',
            '°': ' degrees',
            '(': '',
            ')': '',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text.strip()
    
    def _speech_worker(self):
        """
        Background worker thread for TTS.
        
        Continuously processes the speech queue.
        """
        while self.is_running:
            try:
                # Get next text from queue (blocking with timeout)
                text = self.speech_queue.get(timeout=1.0)
                
                if text and self.engine:
                    # Clean text for speech
                    clean_text = self._clean_text_for_speech(text)
                    
                    if clean_text:
                        # Speak (this blocks until done)
                        self.engine.say(clean_text)
                        self.engine.runAndWait()
                
                self.speech_queue.task_done()
            
            except queue.Empty:
                # No text to speak, continue waiting
                continue
            
            except Exception as e:
                print(f"⚠️ TTS error: {e}")
    
    def speak(self, text):
        """
        Queue text for speech output (non-blocking).
        
        Args:
            text: Text or list of text strings to speak
        """
        if not self.enabled or not self.engine:
            return
        
        # Handle list of strings
        if isinstance(text, list):
            text = ' '.join(text)
        
        # Only queue if not empty
        if text and len(text.strip()) > 0:
            # Clear old items if queue is getting full (keep only latest)
            while self.speech_queue.qsize() > 2:
                try:
                    self.speech_queue.get_nowait()
                    self.speech_queue.task_done()
                except queue.Empty:
                    break
            
            # Add to queue
            self.speech_queue.put(text)
    
    def stop(self):
        """Stop the TTS engine and background thread."""
        self.is_running = False
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass


# Module-level instance (lazy initialization)
_speaker = None


def get_speaker():
    """Get or create the global speaker instance."""
    global _speaker
    if _speaker is None:
        _speaker = Speaker()
    return _speaker


def speak(text):
    """
    Convenience function for TTS.
    
    Args:
        text: Text or list of text strings to speak
    """
    speaker = get_speaker()
    speaker.speak(text)


def stop_speaker():
    """Stop the global speaker instance."""
    global _speaker
    if _speaker is not None:
        _speaker.stop()
        _speaker = None

