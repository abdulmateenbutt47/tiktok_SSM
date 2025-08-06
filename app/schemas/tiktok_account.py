from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TikTokAccountBase(BaseModel):
    username: str
    device_id: Optional[str] = None
    device_type: Optional[str] = None

class TikTokAccountCreate(TikTokAccountBase):
    cookies: Optional[str] = None
    tokens: Optional[str] = None
    session_data: Optional[str] = None

class TikTokAccountUpdate(BaseModel):
    username: Optional[str] = None
    cookies: Optional[str] = None
    tokens: Optional[str] = None
    session_data: Optional[str] = None
    is_active: Optional[bool] = None
    device_id: Optional[str] = None
    device_type: Optional[str] = None

class TikTokAccountResponse(TikTokAccountBase):
    id: int
    user_id: int
    is_active: bool
    is_verified: bool
    last_login: Optional[datetime] = None
    daily_actions: int
    last_action_time: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True 