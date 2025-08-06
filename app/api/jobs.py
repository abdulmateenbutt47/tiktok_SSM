from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.job_queue import JobQueue, JobType
from app.schemas.job import JobCreate, JobResponse
from app.services.queue_service import QueueService
from loguru import logger

router = APIRouter(prefix="/jobs", tags=["Background Jobs"])

@router.post("/", response_model=JobResponse)
async def create_job(
    job_data: JobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new background job"""
    try:
        queue_service = QueueService(db)
        job = queue_service.create_job(
            user_id=current_user.id,
            job_type=job_data.job_type,
            job_data=job_data.job_data or {},
            priority=job_data.priority
        )
        
        logger.info(f"Job created: {job.id} of type {job.job_type}")
        return job
        
    except Exception as e:
        logger.error(f"Error creating job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating job"
        )

@router.get("/", response_model=List[JobResponse])
async def get_jobs(
    skip: int = 0,
    limit: int = 50,
    job_type: JobType = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get jobs for current user"""
    try:
        queue_service = QueueService(db)
        jobs = queue_service.get_user_jobs(current_user.id, limit)
        
        # Filter by job type if specified
        if job_type:
            jobs = [job for job in jobs if job.job_type == job_type]
        
        return jobs[skip:skip + limit]
        
    except Exception as e:
        logger.error(f"Error getting jobs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving jobs"
        )

@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific job"""
    try:
        queue_service = QueueService(db)
        job = queue_service.get_job_status(job_id)
        
        if not job or job.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found"
            )
        
        return job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving job"
        )

@router.delete("/{job_id}")
async def cancel_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel a job"""
    try:
        queue_service = QueueService(db)
        success = queue_service.cancel_job(job_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found or cannot be cancelled"
            )
        
        return {"message": "Job cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error cancelling job"
        ) 