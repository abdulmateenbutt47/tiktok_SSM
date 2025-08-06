import asyncio
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.action_log import ActionLog, ActionType, ActionStatus
from app.models.tiktok_account import TikTokAccount
from app.services.real_tiktok_api import RealTikTokAPIService
from app.core.encryption import decrypt_data
from loguru import logger

class ActionService:
    """Service for handling TikTok actions (like, comment, follow)"""
    
    def __init__(self, db: Session):
        self.db = db
        self.api_service = RealTikTokAPIService()
    
    async def perform_action(self, action_log: ActionLog) -> bool:
        """Perform a single TikTok action"""
        try:
            # Get account data
            account = self.db.query(TikTokAccount).filter(TikTokAccount.id == action_log.account_id).first()
            if not account or not account.is_active:
                action_log.status = ActionStatus.FAILED
                action_log.error_message = "Account not found or inactive"
                self.db.commit()
                return False
            
            # Update action status
            action_log.status = ActionStatus.IN_PROGRESS
            action_log.started_at = datetime.now()
            self.db.commit()
            
            # Prepare account data
            account_data = {
                "encrypted_cookies": account.encrypted_cookies,
                "encrypted_tokens": account.encrypted_tokens,
                "encrypted_session_data": account.encrypted_session_data,
                "device_id": account.device_id,
                "device_type": account.device_type,
            }
            
            # Perform action based on type
            if action_log.action_type == ActionType.LIKE:
                result = await self.api_service.like_video(account_data, action_log.target_url)
            elif action_log.action_type == ActionType.COMMENT:
                result = await self.api_service.comment_video(account_data, action_log.target_url, action_log.content)
            elif action_log.action_type == ActionType.FOLLOW:
                result = await self.api_service.follow_user(account_data, action_log.target_url)
            elif action_log.action_type == ActionType.SHARE:
                result = await self.api_service.share_video(account_data, action_log.target_url)
            else:
                action_log.status = ActionStatus.FAILED
                action_log.error_message = f"Unsupported action type: {action_log.action_type}"
                self.db.commit()
                return False
            
            # Update action log with results
            action_log.success = result["success"]
            action_log.response_code = result["status_code"]
            action_log.api_response = str(result["response"]) if result["response"] else None
            action_log.error_message = result["error"]
            action_log.completed_at = datetime.now()
            
            if result["success"]:
                action_log.status = ActionStatus.COMPLETED
                # Update account daily actions
                account.daily_actions += 1
                account.last_action_time = datetime.now()
            else:
                action_log.status = ActionStatus.FAILED
            
            self.db.commit()
            return result["success"]
            
        except Exception as e:
            logger.error(f"Error performing action: {str(e)}")
            action_log.status = ActionStatus.FAILED
            action_log.error_message = str(e)
            action_log.completed_at = datetime.now()
            self.db.commit()
            return False
    
    async def perform_bulk_actions(self, user_id: int, action_type: ActionType, target_urls: List[str], 
                                 content: Optional[str] = None, account_ids: Optional[List[int]] = None,
                                 delay_between_actions: int = 5, max_actions_per_account: int = 10) -> Dict[str, Any]:
        """Perform bulk actions across multiple accounts"""
        try:
            # Get accounts to use
            if account_ids:
                accounts = self.db.query(TikTokAccount).filter(
                    TikTokAccount.id.in_(account_ids),
                    TikTokAccount.user_id == user_id,
                    TikTokAccount.is_active == True
                ).all()
            else:
                accounts = self.db.query(TikTokAccount).filter(
                    TikTokAccount.user_id == user_id,
                    TikTokAccount.is_active == True
                ).all()
            
            if not accounts:
                return {
                    "success": False,
                    "message": "No active accounts found",
                    "total_actions": 0,
                    "successful_actions": 0,
                    "failed_actions": 0
                }
            
            # Create action logs
            action_logs = []
            for account in accounts:
                for i, target_url in enumerate(target_urls):
                    if i >= max_actions_per_account:
                        break
                    
                    # Extract target ID from URL
                    target_id = self._extract_target_id(target_url)
                    if not target_id:
                        continue
                    
                    action_log = ActionLog(
                        account_id=account.id,
                        user_id=user_id,
                        action_type=action_type,
                        target_url=target_url,
                        target_id=target_id,
                        content=content,
                        status=ActionStatus.PENDING
                    )
                    self.db.add(action_log)
                    action_logs.append(action_log)
            
            self.db.commit()
            
            # Perform actions with delay
            successful_actions = 0
            failed_actions = 0
            
            for action_log in action_logs:
                success = await self.perform_action(action_log)
                if success:
                    successful_actions += 1
                else:
                    failed_actions += 1
                
                # Add delay between actions
                if delay_between_actions > 0:
                    await asyncio.sleep(delay_between_actions)
            
            return {
                "success": True,
                "message": "Bulk actions completed",
                "total_actions": len(action_logs),
                "successful_actions": successful_actions,
                "failed_actions": failed_actions
            }
            
        except Exception as e:
            logger.error(f"Error performing bulk actions: {str(e)}")
            return {
                "success": False,
                "message": f"Error performing bulk actions: {str(e)}",
                "total_actions": 0,
                "successful_actions": 0,
                "failed_actions": 0
            }
    
    def _extract_target_id(self, url: str) -> Optional[str]:
        """Extract target ID from TikTok URL"""
        try:
            # Simple extraction - in real scenario, this would be more robust
            if "/video/" in url:
                # Extract video ID from URL like https://www.tiktok.com/@username/video/1234567890
                parts = url.split("/video/")
                if len(parts) > 1:
                    return parts[1].split("?")[0]
            elif "/@" in url:
                # Extract user ID from URL like https://www.tiktok.com/@username
                parts = url.split("/@")
                if len(parts) > 1:
                    return parts[1].split("?")[0]
        except Exception as e:
            logger.error(f"Error extracting target ID from URL {url}: {str(e)}")
        
        return None
    
    def get_action_stats(self, user_id: int, days: int = 7) -> Dict[str, Any]:
        """Get action statistics for a user"""
        try:
            from datetime import datetime, timedelta
            
            start_date = datetime.now() - timedelta(days=days)
            
            # Get action counts by type
            action_counts = self.db.query(
                ActionLog.action_type,
                ActionLog.status,
                self.db.func.count(ActionLog.id)
            ).filter(
                ActionLog.user_id == user_id,
                ActionLog.created_at >= start_date
            ).group_by(ActionLog.action_type, ActionLog.status).all()
            
            # Get total actions
            total_actions = self.db.query(ActionLog).filter(
                ActionLog.user_id == user_id,
                ActionLog.created_at >= start_date
            ).count()
            
            # Get successful actions
            successful_actions = self.db.query(ActionLog).filter(
                ActionLog.user_id == user_id,
                ActionLog.created_at >= start_date,
                ActionLog.success == True
            ).count()
            
            return {
                "total_actions": total_actions,
                "successful_actions": successful_actions,
                "success_rate": (successful_actions / total_actions * 100) if total_actions > 0 else 0,
                "action_counts": action_counts
            }
            
        except Exception as e:
            logger.error(f"Error getting action stats: {str(e)}")
            return {
                "total_actions": 0,
                "successful_actions": 0,
                "success_rate": 0,
                "action_counts": []
            } 