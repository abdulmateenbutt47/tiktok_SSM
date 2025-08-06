from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.tiktok_account import TikTokAccount
from app.schemas.tiktok_account import TikTokAccountCreate, TikTokAccountUpdate, TikTokAccountResponse
from app.core.encryption import encrypt_data
from app.services.real_tiktok_api import RealTikTokAPIService
from loguru import logger
import time
from datetime import datetime

router = APIRouter(prefix="/accounts", tags=["TikTok Accounts"])

@router.post("/", response_model=TikTokAccountResponse)
async def create_account(
    account_data: TikTokAccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new TikTok account"""
    try:
        # Check if account already exists
        existing_account = db.query(TikTokAccount).filter(
            TikTokAccount.username == account_data.username,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if existing_account:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account already exists"
            )
        
        # Encrypt sensitive data
        encrypted_cookies = encrypt_data(account_data.cookies) if account_data.cookies else None
        encrypted_tokens = encrypt_data(account_data.tokens) if account_data.tokens else None
        encrypted_session_data = encrypt_data(account_data.session_data) if account_data.session_data else None
        
        # Create account
        account = TikTokAccount(
            username=account_data.username,
            user_id=current_user.id,
            encrypted_cookies=encrypted_cookies,
            encrypted_tokens=encrypted_tokens,
            encrypted_session_data=encrypted_session_data,
            device_id=account_data.device_id,
            device_type=account_data.device_type
        )
        
        db.add(account)
        db.commit()
        db.refresh(account)
        
        logger.info(f"New TikTok account added: {account.username}")
        return account
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating account: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating account"
        )

@router.get("/", response_model=List[TikTokAccountResponse])
async def get_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all TikTok accounts for current user"""
    try:
        accounts = db.query(TikTokAccount).filter(
            TikTokAccount.user_id == current_user.id
        ).all()
        
        return accounts
        
    except Exception as e:
        logger.error(f"Error getting accounts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving accounts"
        )

@router.get("/{account_id}", response_model=TikTokAccountResponse)
async def get_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific TikTok account"""
    try:
        account = db.query(TikTokAccount).filter(
            TikTokAccount.id == account_id,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )
        
        return account
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving account"
        )

@router.put("/{account_id}", response_model=TikTokAccountResponse)
async def update_account(
    account_id: int,
    account_data: TikTokAccountUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a TikTok account"""
    try:
        account = db.query(TikTokAccount).filter(
            TikTokAccount.id == account_id,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )
        
        # Update fields
        if account_data.username is not None:
            account.username = account_data.username
        if account_data.cookies is not None:
            account.encrypted_cookies = encrypt_data(account_data.cookies)
        if account_data.tokens is not None:
            account.encrypted_tokens = encrypt_data(account_data.tokens)
        if account_data.session_data is not None:
            account.encrypted_session_data = encrypt_data(account_data.session_data)
        if account_data.is_active is not None:
            account.is_active = account_data.is_active
        if account_data.device_id is not None:
            account.device_id = account_data.device_id
        if account_data.device_type is not None:
            account.device_type = account_data.device_type
        
        db.commit()
        db.refresh(account)
        
        logger.info(f"Account updated: {account.username}")
        return account
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating account: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating account"
        )

@router.delete("/{account_id}")
async def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a TikTok account"""
    try:
        account = db.query(TikTokAccount).filter(
            TikTokAccount.id == account_id,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )
        
        db.delete(account)
        db.commit()
        
        logger.info(f"Account deleted: {account.username}")
        return {"message": "Account deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting account: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting account"
        )

@router.post("/{account_id}/verify")
async def verify_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify if TikTok account is valid"""
    try:
        account = db.query(TikTokAccount).filter(
            TikTokAccount.id == account_id,
            TikTokAccount.user_id == current_user.id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )
        
        # Prepare account data for verification
        account_data = {
            "encrypted_cookies": account.encrypted_cookies,
            "encrypted_tokens": account.encrypted_tokens,
            "encrypted_session_data": account.encrypted_session_data,
            "device_id": account.device_id,
            "device_type": account.device_type,
        }
        
        # Verify account
        async with RealTikTokAPIService() as api_service:
            result = await api_service.verify_account(account_data)
        
        if result["success"]:
            account.is_verified = True
            account.last_login = datetime.now()
            db.commit()
            logger.info(f"Account verified: {account.username}")
            return {"message": "Account verified successfully", "verified": True}
        else:
            account.is_verified = False
            db.commit()
            logger.warning(f"Account verification failed: {account.username}")
            return {"message": "Account verification failed", "verified": False, "error": result["error"]}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error verifying account"
        ) 