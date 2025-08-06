from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.action_log import ActionLog, ActionType
from app.schemas.action import ActionCreate, ActionResponse, BulkActionCreate
from app.services.action_service import ActionService
from loguru import logger

router = APIRouter(prefix="/actions", tags=["TikTok Actions"])

@router.post("/", response_model=ActionResponse)
async def create_action(
    action_data: ActionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a single TikTok action"""
    try:
        # Verify account belongs to user
        from app.models.tiktok_account import TikTokAccount
        account = db.query(TikTokAccount).filter(
            TikTokAccount.id == action_data.account_id,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )
        
        # Create action log
        action_log = ActionLog(
            account_id=action_data.account_id,
            user_id=current_user.id,
            action_type=action_data.action_type,
            target_url=action_data.target_url,
            target_id=action_data.target_id,
            content=action_data.content,
            status=ActionStatus.PENDING
        )
        
        db.add(action_log)
        db.commit()
        db.refresh(action_log)
        
        # Perform action
        action_service = ActionService(db)
        success = await action_service.perform_action(action_log)
        
        logger.info(f"Action created and performed: {action_log.action_type}")
        return action_log
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating action: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating action"
        )

@router.post("/bulk", response_model=dict)
async def create_bulk_actions(
    bulk_action_data: BulkActionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create bulk TikTok actions"""
    try:
        action_service = ActionService(db)
        
        result = await action_service.perform_bulk_actions(
            user_id=current_user.id,
            action_type=bulk_action_data.action_type,
            target_urls=bulk_action_data.target_urls,
            content=bulk_action_data.content,
            account_ids=bulk_action_data.account_ids,
            delay_between_actions=bulk_action_data.delay_between_actions,
            max_actions_per_account=bulk_action_data.max_actions_per_account
        )
        
        logger.info(f"Bulk actions completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error creating bulk actions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating bulk actions"
        )

@router.get("/", response_model=List[ActionResponse])
async def get_actions(
    skip: int = 0,
    limit: int = 100,
    action_type: ActionType = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get action history for current user"""
    try:
        query = db.query(ActionLog).filter(ActionLog.user_id == current_user.id)
        
        if action_type:
            query = query.filter(ActionLog.action_type == action_type)
        
        actions = query.order_by(ActionLog.created_at.desc()).offset(skip).limit(limit).all()
        
        return actions
        
    except Exception as e:
        logger.error(f"Error getting actions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving actions"
        )

@router.get("/stats")
async def get_action_stats(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get action statistics for current user"""
    try:
        action_service = ActionService(db)
        stats = action_service.get_action_stats(current_user.id, days)
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting action stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving action statistics"
        )

@router.get("/{action_id}", response_model=ActionResponse)
async def get_action(
    action_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific action"""
    try:
        action = db.query(ActionLog).filter(
            ActionLog.id == action_id,
            ActionLog.user_id == current_user.id
        ).first()
        
        if not action:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Action not found"
            )
        
        return action
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting action: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving action"
        ) 