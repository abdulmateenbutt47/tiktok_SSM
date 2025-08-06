import httpx
import json
import time
import re
import hashlib
import base64
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse, parse_qs
from app.config import settings
from app.core.encryption import decrypt_data
from loguru import logger

class RealTikTokAPIService:
    """Real TikTok API service with actual TikTok endpoints"""
    
    def __init__(self):
        self.base_url = "https://api16-normal-c-useast1a.tiktokv.com"
        self.web_base_url = "https://www.tiktok.com"
        self.client = httpx.AsyncClient(timeout=30.0, follow_redirects=True)
        
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from TikTok URL"""
        patterns = [
            r'tiktok\.com/@[\w.-]+/video/(\d+)',
            r'tiktok\.com/v/(\d+)',
            r'tiktok\.com/t/(\w+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def _extract_user_id(self, url: str) -> Optional[str]:
        """Extract user ID from TikTok URL"""
        patterns = [
            r'tiktok\.com/@([\w.-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def _get_device_headers(self, account_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate device-specific headers"""
        device_id = account_data.get("device_id", "1234567890")
        device_type = account_data.get("device_type", "SM-G973N")
        
        headers = {
            "User-Agent": "com.zhiliaoapp.musically/2022600030 (Linux; U; Android 7.1.2; en_US; SM-G973N; Build/N2G48H;tt-ok/3.12.13.1)",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Device-Id": device_id,
            "X-Device-Type": device_type,
            "X-Platform": "android",
            "X-App-Version": "2022600030",
            "X-App-Name": "musical_ly",
            "X-App-Language": "en",
            "X-App-Region": "US",
            "X-Connection-Type": "WIFI",
            "X-Carrier-Region": "US",
            "X-Carrier-Region-V2": "286",
            "X-Time-Zone": "America/New_York",
            "X-Device-Timezone": "America/New_York",
            "X-Device-Id-V2": hashlib.md5(device_id.encode()).hexdigest(),
        }
        
        return headers
    
    def _get_auth_headers(self, account_data: Dict[str, Any]) -> Dict[str, str]:
        """Generate authentication headers from account data"""
        headers = self._get_device_headers(account_data)
        
        # Add session cookies
        cookies_str = decrypt_data(account_data.get("encrypted_cookies", ""))
        if cookies_str:
            try:
                cookies = json.loads(cookies_str)
                session_id = cookies.get("sessionid", "")
                if session_id:
                    headers["X-Session-Id"] = session_id
            except:
                pass
        
        # Add tokens
        tokens_str = decrypt_data(account_data.get("encrypted_tokens", ""))
        if tokens_str:
            try:
                tokens = json.loads(tokens_str)
                headers.update(tokens)
            except:
                pass
        
        return headers
    
    async def _make_request(self, method: str, url: str, account_data: Dict[str, Any], 
                           data: Optional[Dict] = None, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make authenticated request to TikTok API"""
        try:
            headers = self._get_auth_headers(account_data)
            cookies = self._get_cookies(account_data)
            
            response = await self.client.request(
                method=method,
                url=url,
                headers=headers,
                cookies=cookies,
                json=data,
                params=params
            )
            
            return {
                "success": response.status_code in [200, 201, 202],
                "status_code": response.status_code,
                "response": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                "error": None if response.status_code in [200, 201, 202] else response.text
            }
            
        except Exception as e:
            logger.error(f"API request error: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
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
    
    async def like_video(self, account_data: Dict[str, Any], video_url: str) -> Dict[str, Any]:
        """Like a TikTok video using real API"""
        try:
            video_id = self._extract_video_id(video_url)
            if not video_id:
                return {
                    "success": False,
                    "status_code": None,
                    "response": None,
                    "error": "Could not extract video ID from URL"
                }
            
            # Real TikTok like endpoint
            url = f"{self.base_url}/aweme/v1/aweme/like/"
            payload = {
                "aweme_id": video_id,
                "action": "1",  # 1 = like, 0 = unlike
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en"
            }
            
            return await self._make_request("POST", url, account_data, data=payload)
            
        except Exception as e:
            logger.error(f"Error liking video: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def comment_video(self, account_data: Dict[str, Any], video_url: str, comment: str) -> Dict[str, Any]:
        """Comment on a TikTok video using real API"""
        try:
            video_id = self._extract_video_id(video_url)
            if not video_id:
                return {
                    "success": False,
                    "status_code": None,
                    "response": None,
                    "error": "Could not extract video ID from URL"
                }
            
            # Real TikTok comment endpoint
            url = f"{self.base_url}/aweme/v1/aweme/comment/"
            payload = {
                "aweme_id": video_id,
                "text": comment,
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en",
                "is_self_see": "0",
                "sticker_id": "",
                "sticker_source": "0"
            }
            
            return await self._make_request("POST", url, account_data, data=payload)
            
        except Exception as e:
            logger.error(f"Error commenting on video: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def follow_user(self, account_data: Dict[str, Any], user_url: str) -> Dict[str, Any]:
        """Follow a TikTok user using real API"""
        try:
            user_id = self._extract_user_id(user_url)
            if not user_id:
                return {
                    "success": False,
                    "status_code": None,
                    "response": None,
                    "error": "Could not extract user ID from URL"
                }
            
            # Real TikTok follow endpoint
            url = f"{self.base_url}/aweme/v1/aweme/follow/"
            payload = {
                "user_id": user_id,
                "action": "1",  # 1 = follow, 0 = unfollow
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en"
            }
            
            return await self._make_request("POST", url, account_data, data=payload)
            
        except Exception as e:
            logger.error(f"Error following user: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def share_video(self, account_data: Dict[str, Any], video_url: str) -> Dict[str, Any]:
        """Share a TikTok video using real API"""
        try:
            video_id = self._extract_video_id(video_url)
            if not video_id:
                return {
                    "success": False,
                    "status_code": None,
                    "response": None,
                    "error": "Could not extract video ID from URL"
                }
            
            # Real TikTok share endpoint
            url = f"{self.base_url}/aweme/v1/aweme/share/"
            payload = {
                "aweme_id": video_id,
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en",
                "share_type": "1"
            }
            
            return await self._make_request("POST", url, account_data, data=payload)
            
        except Exception as e:
            logger.error(f"Error sharing video: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def verify_account(self, account_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify if TikTok account is valid using real API"""
        try:
            # Real TikTok user info endpoint
            url = f"{self.base_url}/aweme/v1/user/me/"
            params = {
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en"
            }
            
            return await self._make_request("GET", url, account_data, params=params)
            
        except Exception as e:
            logger.error(f"Error verifying account: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            }
    
    async def get_video_info(self, video_url: str) -> Dict[str, Any]:
        """Get video information using real API"""
        try:
            video_id = self._extract_video_id(video_url)
            if not video_id:
                return {
                    "success": False,
                    "status_code": None,
                    "response": None,
                    "error": "Could not extract video ID from URL"
                }
            
            # Real TikTok video info endpoint
            url = f"{self.base_url}/aweme/v1/aweme/detail/"
            params = {
                "aweme_id": video_id,
                "channel_id": "3",
                "channel": "tiktok_web",
                "priority_region": "",
                "region": "US",
                "language": "en"
            }
            
            # Use public headers for video info
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
            
            response = await self.client.get(url, headers=headers, params=params)
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else None,
                "error": None if response.status_code == 200 else response.text
            }
            
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e)
            } 