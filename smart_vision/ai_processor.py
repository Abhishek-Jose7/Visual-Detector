"""
AI processing module using FLAN-T5 for natural language generation.

Generates human-friendly responses combining 2D/3D object detection,
text recognition, summarization, and question answering.
"""

import sys
import os
# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import warnings
warnings.filterwarnings('ignore')

import config

# Import required modules for AI processing
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


class AIProcessor:
    """
    Natural language processor using FLAN-T5 for generating responses.
    
    Combines object detection results, 3D information, and OCR text
    into natural, conversational responses.
    """
    
    def __init__(self):
        """Initialize FLAN-T5 model if available."""
        # Check if AI processing is enabled
        if hasattr(config, 'ENABLE_AI_PROCESSING') and not config.ENABLE_AI_PROCESSING:
            print("🤖 AI processing disabled for performance")
            self.model = None
            self.tokenizer = None
            return

        try:
            print("🤖 Loading FLAN-T5 model...")
            model_name = getattr(config, 'FLAN_MODEL', 'google/flan-t5-small')
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            
            print(f"✓ FLAN-T5 model loaded: {model_name}")
            
        except Exception as e:
            print(f"⚠️ Failed to load FLAN-T5 model: {e}")
            print("   AI processing will be disabled")
            self.model = None
            self.tokenizer = None

    def process(self, detection_results=None, text_result=None):
        """
        Main processing function for generating responses.
        
        Args:
            detection_results: Universal detector results dict or list of detections
            text_result: Text result dict
            
        Returns:
            List of response strings for overlay display
        """
        # If no models are available, return empty responses
        if not hasattr(config, 'ENABLE_AI_PROCESSING') or not config.ENABLE_AI_PROCESSING:
            return []
        if self.model is None or self.tokenizer is None:
            return []

        # Handle both old format (list of detections) and new format (results dict)
        if isinstance(detection_results, dict) and 'detections' in detection_results:
            detections = detection_results['detections']
        elif isinstance(detection_results, list):
            detections = detection_results
        else:
            detections = []

        # Get top detection (already sorted by confidence)
        top_detection = detections[0] if detections and len(detections) > 0 else None

        # Generate combined response
        responses = self.generate_combined_response(top_detection, text_result)

        return responses

    def generate_combined_response(self, detection, text_result):
        """
        Generate a combined response from detection and text results.
        
        Args:
            detection: Top detection dict
            text_result: Text result dict
            
        Returns:
            List of response strings
        """
        responses = []
        
        try:
            # Process detection if available
            if detection:
                detection_response = self._analyze_detection(detection)
                if detection_response:
                    responses.append(detection_response)
            
            # Process text if available
            if text_result and text_result.get('text'):
                text_response = self._analyze_text_content(text_result['text'])
                if text_response:
                    responses.append(text_response)
            
            # If we have both detection and text, create a combined response
            if detection and text_result and text_result.get('text'):
                combined_response = self._create_combined_response(detection, text_result)
                if combined_response:
                    responses.append(combined_response)
            
        except Exception as e:
            print(f"⚠️ AI processing error: {e}")
        
        return responses[:2]  # Limit to 2 responses for display

    def _analyze_detection(self, detection):
        """Analyze a single detection and generate response."""
        try:
            obj_class = detection.get('class', 'object')
            confidence = detection.get('confidence', 0.0)
            
            # Create a simple prompt for the model
            prompt = f"Describe this {obj_class} object briefly:"
            
            # Generate response
            response = self._generate_text(prompt)
            
            if response:
                return f"🔍 {obj_class}: {response}"
            
        except Exception as e:
            print(f"⚠️ Detection analysis error: {e}")
        
        return None

    def _analyze_text_content(self, text):
        """Analyze text content and generate response."""
        try:
            # Only process if text is meaningful
            if not text or len(text.strip()) < 3:
                return None
                
            # Create a simple prompt for text analysis
            prompt = f"What does this text say: {text[:50]}"
            
            # Generate response
            response = self._generate_text(prompt)
            
            if response and len(response) > 5:
                return f"📝 Text: {response}"
            
        except Exception as e:
            print(f"⚠️ Text analysis error: {e}")
        
        return None

    def _create_combined_response(self, detection, text_result):
        """Create a combined response from detection and text."""
        try:
            obj_class = detection.get('class', 'object')
            text = text_result.get('text', '')
            
            # Create a combined prompt
            prompt = f"Describe what you see: {obj_class} with text '{text[:50]}'"
            
            # Generate response
            response = self._generate_text(prompt)
            
            if response:
                return f"🎯 Combined: {response}"
            
        except Exception as e:
            print(f"⚠️ Combined analysis error: {e}")
        
        return None

    def _generate_text(self, prompt, max_length=30):
        """
        Generate text using the FLAN-T5 model.
        
        Args:
            prompt: Input prompt string
            max_length: Maximum length of generated text
            
        Returns:
            Generated text string or None if failed
        """
        try:
            if self.model is None or self.tokenizer is None:
                return None
            
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt", max_length=256, truncation=True)
            
            # Generate response with more conservative settings
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs.input_ids,
                    max_length=max_length,
                    num_beams=1,  # Use greedy decoding for more consistent results
                    early_stopping=True,
                    do_sample=False,
                    temperature=0.7,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Clean up response - remove the original prompt
            response = response.replace(prompt, "").strip()
            
            # Only return meaningful responses
            if response and len(response) > 3 and len(response) < 50:
                # Filter out common meaningless responses
                if not any(word in response.lower() for word in ['hammer', 'hammer', '????', '...', 'text', 'object']):
                    return response
            
        except Exception as e:
            print(f"⚠️ Text generation error: {e}")
        
        return None

    def generate_simple_response(self, detections, text_results=None):
        """
        Generate simple responses without heavy AI processing.
        
        Args:
            detections: List of detection dictionaries
            text_results: Optional text results
            
        Returns:
            List of simple response strings
        """
        responses = []
        
        try:
            # Process detections
            if detections:
                for detection in detections[:3]:  # Limit to top 3
                    obj_class = detection.get('class', 'object')
                    confidence = detection.get('confidence', 0.0)
                    
                    if confidence > 0.5:  # Only high confidence detections
                        responses.append(f"🔍 {obj_class} ({confidence:.2f})")
            
            # Process text results
            if text_results:
                for obj_type, text in text_results.items():
                    if text.strip():
                        responses.append(f"📝 {obj_type}: {text[:30]}{'...' if len(text) > 30 else ''}")
            
        except Exception as e:
            print(f"⚠️ Simple response error: {e}")
        
        return responses[:3]  # Limit to 3 responses
