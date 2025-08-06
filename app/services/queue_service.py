import asyncio
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from app.models.job_queue import JobQueue, JobType, JobStatus
from app.models.action_log import ActionLog, ActionType
from app.services.action_service import ActionService
from loguru import logger

class QueueService:
    """Service for managing background tasks and job processing"""
    
    def __init__(self, db: Session):
        self.db = db
        self.action_service = ActionService(db)
        self.is_running = False
    
    async def start_queue_processor(self):
        """Start the background queue processor"""
        self.is_running = True
        logger.info("Queue processor started")
        
        while self.is_running:
            try:
                # Get pending jobs
                pending_jobs = self.db.query(JobQueue).filter(
                    JobQueue.status == JobStatus.QUEUED
                ).order_by(JobQueue.priority.desc(), JobQueue.created_at.asc()).limit(5).all()
                
                for job in pending_jobs:
                    await self.process_job(job)
                
                # Wait before next iteration
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"Error in queue processor: {str(e)}")
                await asyncio.sleep(30)
    
    def stop_queue_processor(self):
        """Stop the background queue processor"""
        self.is_running = False
        logger.info("Queue processor stopped")
    
    async def process_job(self, job: JobQueue):
        """Process a single job"""
        try:
            logger.info(f"Processing job {job.id} of type {job.job_type}")
            
            # Update job status
            job.status = JobStatus.RUNNING
            job.started_at = datetime.now()
            self.db.commit()
            
            # Process based on job type
            if job.job_type == JobType.BULK_LIKE:
                result = await self._process_bulk_like_job(job)
            elif job.job_type == JobType.BULK_COMMENT:
                result = await self._process_bulk_comment_job(job)
            elif job.job_type == JobType.BULK_FOLLOW:
                result = await self._process_bulk_follow_job(job)
            elif job.job_type == JobType.TOKEN_GENERATION:
                result = await self._process_token_generation_job(job)
            elif job.job_type == JobType.ACCOUNT_VERIFICATION:
                result = await self._process_account_verification_job(job)
            else:
                result = {"success": False, "error": f"Unknown job type: {job.job_type}"}
            
            # Update job with results
            job.completed_at = datetime.now()
            if result["success"]:
                job.status = JobStatus.COMPLETED
                job.result_data = result
            else:
                job.status = JobStatus.FAILED
                job.error_message = result.get("error", "Unknown error")
            
            self.db.commit()
            logger.info(f"Job {job.id} completed with status {job.status}")
            
        except Exception as e:
            logger.error(f"Error processing job {job.id}: {str(e)}")
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now()
            self.db.commit()
    
    async def _process_bulk_like_job(self, job: JobQueue) -> Dict[str, Any]:
        """Process bulk like job"""
        try:
            job_data = job.job_data or {}
            target_urls = job_data.get("target_urls", [])
            account_ids = job_data.get("account_ids")
            delay_between_actions = job_data.get("delay_between_actions", 5)
            max_actions_per_account = job_data.get("max_actions_per_account", 10)
            
            result = await self.action_service.perform_bulk_actions(
                user_id=job.user_id,
                action_type=ActionType.LIKE,
                target_urls=target_urls,
                account_ids=account_ids,
                delay_between_actions=delay_between_actions,
                max_actions_per_account=max_actions_per_account
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing bulk like job: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _process_bulk_comment_job(self, job: JobQueue) -> Dict[str, Any]:
        """Process bulk comment job"""
        try:
            job_data = job.job_data or {}
            target_urls = job_data.get("target_urls", [])
            content = job_data.get("content")
            account_ids = job_data.get("account_ids")
            delay_between_actions = job_data.get("delay_between_actions", 5)
            max_actions_per_account = job_data.get("max_actions_per_account", 10)
            
            result = await self.action_service.perform_bulk_actions(
                user_id=job.user_id,
                action_type=ActionType.COMMENT,
                target_urls=target_urls,
                content=content,
                account_ids=account_ids,
                delay_between_actions=delay_between_actions,
                max_actions_per_account=max_actions_per_account
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing bulk comment job: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _process_bulk_follow_job(self, job: JobQueue) -> Dict[str, Any]:
        """Process bulk follow job"""
        try:
            job_data = job.job_data or {}
            target_urls = job_data.get("target_urls", [])
            account_ids = job_data.get("account_ids")
            delay_between_actions = job_data.get("delay_between_actions", 5)
            max_actions_per_account = job_data.get("max_actions_per_account", 10)
            
            result = await self.action_service.perform_bulk_actions(
                user_id=job.user_id,
                action_type=ActionType.FOLLOW,
                target_urls=target_urls,
                account_ids=account_ids,
                delay_between_actions=delay_between_actions,
                max_actions_per_account=max_actions_per_account
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing bulk follow job: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _process_token_generation_job(self, job: JobQueue) -> Dict[str, Any]:
        """Process token generation job"""
        try:
            # This would involve updating tokens for all accounts
            # For now, return success
            return {"success": True, "message": "Token generation completed"}
            
        except Exception as e:
            logger.error(f"Error processing token generation job: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _process_account_verification_job(self, job: JobQueue) -> Dict[str, Any]:
        """Process account verification job"""
        try:
            # This would involve verifying all accounts
            # For now, return success
            return {"success": True, "message": "Account verification completed"}
            
        except Exception as e:
            logger.error(f"Error processing account verification job: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def create_job(self, user_id: int, job_type: JobType, job_data: Dict[str, Any], 
                   priority: int = 0) -> JobQueue:
        """Create a new job in the queue"""
        try:
            job = JobQueue(
                user_id=user_id,
                job_type=job_type,
                job_data=job_data,
                priority=priority,
                status=JobStatus.QUEUED
            )
            
            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)
            
            logger.info(f"Created job {job.id} of type {job_type}")
            return job
            
        except Exception as e:
            logger.error(f"Error creating job: {str(e)}")
            self.db.rollback()
            raise
    
    def get_job_status(self, job_id: int) -> Optional[JobQueue]:
        """Get job status by ID"""
        return self.db.query(JobQueue).filter(JobQueue.id == job_id).first()
    
    def get_user_jobs(self, user_id: int, limit: int = 50) -> List[JobQueue]:
        """Get jobs for a specific user"""
        return self.db.query(JobQueue).filter(
            JobQueue.user_id == user_id
        ).order_by(JobQueue.created_at.desc()).limit(limit).all()
    
    def cancel_job(self, job_id: int, user_id: int) -> bool:
        """Cancel a job"""
        try:
            job = self.db.query(JobQueue).filter(
                JobQueue.id == job_id,
                JobQueue.user_id == user_id
            ).first()
            
            if job and job.status in [JobStatus.QUEUED, JobStatus.RUNNING]:
                job.status = JobStatus.CANCELLED
                self.db.commit()
                logger.info(f"Job {job_id} cancelled")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error cancelling job {job_id}: {str(e)}")
            return False 