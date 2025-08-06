import httpx
import json
import time
from typing import Dict, Any, Optional
from app.config import settings
from app.services.token_generator import TokenGenerator
from app.core.encryption import decrypt_data
from loguru import logger

class TikTokAPIService:
    """Service for handling TikTok API requests"""
    
    def __init__(self):
        self.base_url = settings.tiktok_api_base_url
        self.token_generator = TokenGenerator()
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    def _get_headers(self, account_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate headers for TikTok API requests"""
        headers = {
            "User-Agent": "com.zhiliaoapp.musically/2022600030 (Linux; U; Android 7.1.2; en_US; SM-G973N; Build/N2G48H;tt-ok/3.12.13.1)",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Device-Id": account_data.get("device_id", settings.tiktok_device_id),
            "X-Device-Type": account_data.get("device_type", settings.tiktok_device_type),
        }
        
        # Add dynamic tokens
        tokens = self.token_generator.generate_tokens()
        headers.update(tokens)
        
        return headers
    
    def _get_cookies(self, account_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract cookies from account data"""
        cookies_str = decrypt_data(account_data.get("encrypted_cookies", ""))
        if not cookies_str:
            return {}
        
        try:
            return json.loads(cookies_str)
        except json.JSONDecodeError:
            logger.warning("Invalid cookies format")
            return {}
    
    async def like_video(self, account_data: Dict[str, Any], video_id: str) -> Dict[str, Any]:
        """Like a TikTok video"""
        try:
            headers = self._get_headers(account_data)
            cookies = self._get_cookies(account_data)
            
            payload = {
                "video_id": video_id,
                "action": "like"
            }
            
            response = await self.client.post(
                f"{self.base_url}/aweme/v1/aweme/like/",
                headers=headers,
                cookies=cookies,
                json=payload
            )
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
        except Exception as e:
            logger.error(f"Error liking video: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def comment_video(self, account_data: Dict[str, Any], video_id: str, comment: str) -> Dict[str, Any]:
        """Comment on a TikTok video"""
        try:
            headers = self._get_headers(account_data)
            cookies = self._get_cookies(account_data)
            
            payload = {
                "video_id": video_id,
                "text": comment,
                "action": "comment"
            }
            
            response = await self.client.post(
                f"{self.base_url}/aweme/v1/aweme/comment/",
                headers=headers,
                cookies=cookies,
                json=payload
            )
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
        except Exception as e:
            logger.error(f"Error commenting on video: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def follow_user(self, account_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Follow a TikTok user"""
        try:
            headers = self._get_headers(account_data)
            cookies = self._get_cookies(account_data)
            
            payload = {
                "user_id": user_id,
                "action": "follow"
            }
            
            response = await self.client.post(
                f"{self.base_url}/aweme/v1/aweme/follow/",
                headers=headers,
                cookies=cookies,
                json=payload
            )
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
        except Exception as e:
            logger.error(f"Error following user: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def verify_account(self, account_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify if TikTok account is valid"""
        try:
            headers = self._get_headers(account_data)
            cookies = self._get_cookies(account_data)
            
            response = await self.client.get(
                f"{self.base_url}/aweme/v1/user/me/",
                headers=headers,
                cookies=cookies
            )
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
        except Exception as e:
            logger.error(f"Error verifying account: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            } 