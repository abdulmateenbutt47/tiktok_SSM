from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class JobType(str, enum.Enum):
    BULK_LIKE = "bulk_like"
    BULK_COMMENT = "bulk_comment"
    BULK_FOLLOW = "bulk_follow"
    TOKEN_GENERATION = "token_generation"
    ACCOUNT_VERIFICATION = "account_verification"

class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class JobQueue(Base):
    __tablename__ = "job_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Job details
    job_type = Column(Enum(JobType), nullable=False)
    job_data = Column(JSON, nullable=True)  # Store job parameters
    priority = Column(Integer, default=0)
    
    # Status and progress
    status = Column(Enum(JobStatus), default=JobStatus.QUEUED)
    progress = Column(Integer, default=0)  # 0-100
    total_items = Column(Integer, default=0)
    completed_items = Column(Integer, default=0)
    
    # Results
    result_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Timing
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    
    def __repr__(self):
        return f"<JobQueue(id={self.id}, job_type='{self.job_type}', status='{self.status}')>" 