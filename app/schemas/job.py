from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.job_queue import JobType, JobStatus

class JobBase(BaseModel):
    job_type: JobType
    job_data: Optional[Dict[str, Any]] = None
    priority: int = 0

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    status: Optional[JobStatus] = None
    progress: Optional[int] = None
    total_items: Optional[int] = None
    completed_items: Optional[int] = None
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class JobResponse(JobBase):
    id: int
    user_id: int
    status: JobStatus
    progress: int
    total_items: int
    completed_items: int
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True 