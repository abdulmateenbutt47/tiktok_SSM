import hashlib
import time
import random
import string
from typing import Dict, Any
from app.config import settings
from loguru import logger

class TokenGenerator:
    """Service for generating TikTok API tokens (X-Ladon, X-Argus, X-Gorgon, X-Khronos)"""
    
    def __init__(self):
        self.device_id = settings.tiktok_device_id
        self.device_type = settings.tiktok_device_type
    
    def generate_x_khronos(self) -> str:
        """Generate X-Khronos timestamp token"""
        return str(int(time.time()))
    
    def generate_x_ladon(self, payload: str = "") -> str:
        """Generate X-Ladon token"""
        # Simplified implementation - in real scenario, this would be more complex
        timestamp = self.generate_x_khronos()
        device_id = self.device_id
        
        # Create a hash based on timestamp, device_id, and payload
        data = f"{timestamp}{device_id}{payload}"
        ladon = hashlib.md5(data.encode()).hexdigest()
        
        return ladon
    
    def generate_x_argus(self, payload: str = "") -> str:
        """Generate X-Argus token"""
        # Simplified implementation - in real scenario, this would be more complex
        timestamp = self.generate_x_khronos()
        device_id = self.device_id
        
        # Create a hash based on timestamp, device_id, and payload
        data = f"{timestamp}{device_id}{payload}"
        argus = hashlib.sha256(data.encode()).hexdigest()
        
        return argus
    
    def generate_x_gorgon(self, url: str, payload: str = "") -> str:
        """Generate X-Gorgon token"""
        # Simplified implementation - in real scenario, this would be more complex
        timestamp = self.generate_x_khronos()
        device_id = self.device_id
        
        # Create a hash based on URL, timestamp, device_id, and payload
        data = f"{url}{timestamp}{device_id}{payload}"
        gorgon = hashlib.sha256(data.encode()).hexdigest()
        
        return gorgon
    
    def generate_device_id(self) -> str:
        """Generate a random device ID"""
        # Generate a random device ID similar to TikTok's format
        chars = string.ascii_lowercase + string.digits
        device_id = ''.join(random.choice(chars) for _ in range(16))
        return device_id
    
    def generate_tokens(self, url: str = "", payload: str = "") -> Dict[str, str]:
        """Generate all required TikTok API tokens"""
        try:
            timestamp = self.generate_x_khronos()
            ladon = self.generate_x_ladon(payload)
            argus = self.generate_x_argus(payload)
            gorgon = self.generate_x_gorgon(url, payload)
            
            tokens = {
                "X-Khronos": timestamp,
                "X-Ladon": ladon,
                "X-Argus": argus,
                "X-Gorgon": gorgon,
            }
            
            logger.debug(f"Generated tokens: {tokens}")
            return tokens
            
        except Exception as e:
            logger.error(f"Error generating tokens: {str(e)}")
            # Return fallback tokens
            return {
                "X-Khronos": str(int(time.time())),
                "X-Ladon": "fallback_ladon",
                "X-Argus": "fallback_argus",
                "X-Gorgon": "fallback_gorgon",
            }
    
    def validate_tokens(self, tokens: Dict[str, str]) -> bool:
        """Validate if generated tokens are in correct format"""
        required_tokens = ["X-Khronos", "X-Ladon", "X-Argus", "X-Gorgon"]
        
        for token_name in required_tokens:
            if token_name not in tokens or not tokens[token_name]:
                return False
        
        # Validate timestamp
        try:
            timestamp = int(tokens["X-Khronos"])
            current_time = int(time.time())
            # Check if timestamp is within reasonable range (within 1 hour)
            if abs(current_time - timestamp) > 3600:
                return False
        except ValueError:
            return False
        
        return True 