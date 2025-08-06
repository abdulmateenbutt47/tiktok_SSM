from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.action_log import ActionType, ActionStatus

class ActionBase(BaseModel):
    action_type: ActionType
    target_url: Optional[str] = None
    target_id: Optional[str] = None
    content: Optional[str] = None

class ActionCreate(ActionBase):
    account_id: int

class ActionResponse(ActionBase):
    id: int
    account_id: int
    user_id: int
    status: ActionStatus
    success: bool
    error_message: Optional[str] = None
    api_response: Optional[str] = None
    response_code: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

class BulkActionCreate(BaseModel):
    action_type: ActionType
    target_urls: List[str]
    content: Optional[str] = None  # For comments
    account_ids: Optional[List[int]] = None  # If None, use all user accounts
    delay_between_actions: int = 5  # seconds
    max_actions_per_account: int = 10 