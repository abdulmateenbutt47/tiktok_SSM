from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class ActionType(str, enum.Enum):
    LIKE = "like"
    COMMENT = "comment"
    FOLLOW = "follow"
    SHARE = "share"
    VIEW = "view"

class ActionStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ActionLog(Base):
    __tablename__ = "action_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("tiktok_accounts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Action details
    action_type = Column(Enum(ActionType), nullable=False)
    target_url = Column(String(500), nullable=True)
    target_id = Column(String(100), nullable=True)
    content = Column(Text, nullable=True)  # For comments
    
    # Status and results
    status = Column(Enum(ActionStatus), default=ActionStatus.PENDING)
    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    
    # API response
    api_response = Column(Text, nullable=True)
    response_code = Column(Integer, nullable=True)
    
    # Timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    account = relationship("TikTokAccount", back_populates="action_logs")
    user = relationship("User")
    
    def __repr__(self):
        return f"<ActionLog(id={self.id}, action_type='{self.action_type}', status='{self.status}')>" 