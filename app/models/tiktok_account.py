from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class TikTokAccount(Base):
    __tablename__ = "tiktok_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Encrypted storage for sensitive data
    encrypted_cookies = Column(Text, nullable=True)
    encrypted_tokens = Column(Text, nullable=True)
    encrypted_session_data = Column(Text, nullable=True)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Rate limiting
    daily_actions = Column(Integer, default=0)
    last_action_time = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    device_id = Column(String(100), nullable=True)
    device_type = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="tiktok_accounts")
    action_logs = relationship("ActionLog", back_populates="account")
    
    def __repr__(self):
        return f"<TikTokAccount(id={self.id}, username='{self.username}', is_active={self.is_active})>" 