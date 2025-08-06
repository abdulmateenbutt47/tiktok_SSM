#!/usr/bin/env python3
"""
Script to add real TikTok accounts with actual cookies and tokens
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import requests
from app.database import get_db, engine, Base
from app.models.user import User
from app.models.tiktok_account import TikTokAccount
from app.core.encryption import encrypt_data
from app.services.real_tiktok_api import RealTikTokAPIService

def create_sample_user():
    """Create a sample user if none exists"""
    db = next(get_db())
    
    try:
        # Check if user exists
        user = db.query(User).filter(User.username == "admin").first()
        if not user:
            from app.core.security import get_password_hash
            user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                role="admin"
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print("✅ Created admin user (username: admin, password: admin123)")
        else:
            print("✅ Admin user already exists")
        
        return user.id
        
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        return None
    finally:
        db.close()

async def add_real_account():
    """Add a real TikTok account with cookies and tokens"""
    print("🎵 TikTok SMM Panel - Add Real Account")
    print("=" * 50)
    
    # Create user if needed
    user_id = create_sample_user()
    if not user_id:
        print("❌ Failed to create user")
        return
    
    print("\n📋 Instructions for getting TikTok cookies:")
    print("1. Open TikTok in your browser")
    print("2. Login to your TikTok account")
    print("3. Open Developer Tools (F12)")
    print("4. Go to Application/Storage tab")
    print("5. Find 'Cookies' and copy the sessionid value")
    print("6. Also copy other important cookies like:")
    print("   - sessionid")
    print("   - tt_chain_token")
    print("   - msToken")
    print("   - ttwid")
    print("=" * 50)
    
    # Get account details
    username = input("Enter TikTok username: ").strip()
    if not username:
        print("❌ Username is required")
        return
    
    device_id = input("Enter device ID (or press Enter for default): ").strip() or "1234567890"
    device_type = input("Enter device type (or press Enter for default): ").strip() or "SM-G973N"
    
    print("\n📋 Enter TikTok cookies (JSON format):")
    print("Example: {\"sessionid\": \"your_session_id\", \"tt_chain_token\": \"your_token\"}")
    cookies_input = input("Cookies: ").strip()
    
    if not cookies_input:
        print("❌ Cookies are required")
        return
    
    try:
        cookies = json.loads(cookies_input)
    except json.JSONDecodeError:
        print("❌ Invalid JSON format for cookies")
        return
    
    # Get tokens (optional)
    print("\n📋 Enter TikTok tokens (JSON format, optional):")
    print("Example: {\"X-Ladon\": \"token1\", \"X-Argus\": \"token2\"}")
    tokens_input = input("Tokens (or press Enter to skip): ").strip()
    
    tokens = {}
    if tokens_input:
        try:
            tokens = json.loads(tokens_input)
        except json.JSONDecodeError:
            print("❌ Invalid JSON format for tokens")
            return
    
    # Add account to database
    db = next(get_db())
    
    try:
        # Check if account already exists
        existing = db.query(TikTokAccount).filter(TikTokAccount.username == username).first()
        if existing:
            print(f"❌ Account {username} already exists")
            return
        
        # Create account
        account = TikTokAccount(
            username=username,
            user_id=user_id,
            encrypted_cookies=encrypt_data(json.dumps(cookies)),
            encrypted_tokens=encrypt_data(json.dumps(tokens)),
            device_id=device_id,
            device_type=device_type,
            is_active=True,
            is_verified=False
        )
        
        db.add(account)
        db.commit()
        db.refresh(account)
        
        print(f"✅ Account {username} added successfully!")
        
        # Verify account
        print("🔍 Verifying account...")
        account_data = {
            "encrypted_cookies": account.encrypted_cookies,
            "encrypted_tokens": account.encrypted_tokens,
            "device_id": account.device_id,
            "device_type": account.device_type,
        }
        
        api_service = RealTikTokAPIService()
        result = await api_service.verify_account(account_data)
        
        if result["success"]:
            account.is_verified = True
            db.commit()
            print("✅ Account verified successfully!")
        else:
            print(f"⚠️ Account verification failed: {result.get('error', 'Unknown error')}")
            print("The account was added but may need additional configuration.")
        
    except Exception as e:
        print(f"❌ Error adding account: {e}")
        db.rollback()
    finally:
        db.close()

def list_accounts():
    """List all TikTok accounts"""
    db = next(get_db())
    
    try:
        accounts = db.query(TikTokAccount).all()
        
        if not accounts:
            print("📭 No accounts found")
            return
        
        print("📋 TikTok Accounts:")
        print("=" * 50)
        
        for account in accounts:
            user = db.query(User).filter(User.id == account.user_id).first()
            status = "✅ Active" if account.is_active else "❌ Inactive"
            verified = "✅ Verified" if account.is_verified else "❌ Not Verified"
            
            print(f"Username: @{account.username}")
            print(f"Owner: {user.username if user else 'Unknown'}")
            print(f"Status: {status}")
            print(f"Verified: {verified}")
            print(f"Device: {account.device_type}")
            print(f"Daily Actions: {account.daily_actions}")
            print("-" * 30)
        
    except Exception as e:
        print(f"❌ Error listing accounts: {e}")
    finally:
        db.close()

async def test_account(username):
    """Test a specific account"""
    db = next(get_db())
    
    try:
        account = db.query(TikTokAccount).filter(TikTokAccount.username == username).first()
        if not account:
            print(f"❌ Account {username} not found")
            return
        
        print(f"🧪 Testing account: @{username}")
        print("=" * 50)
        
        account_data = {
            "encrypted_cookies": account.encrypted_cookies,
            "encrypted_tokens": account.encrypted_tokens,
            "device_id": account.device_id,
            "device_type": account.device_type,
        }
        
        api_service = RealTikTokAPIService()
        result = await api_service.verify_account(account_data)
        
        if result["success"]:
            print("✅ Account is working!")
            print(f"Response: {result['response']}")
        else:
            print("❌ Account verification failed")
            print(f"Error: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Error testing account: {e}")
    finally:
        db.close()

def main():
    """Main function"""
    import asyncio
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "add":
            asyncio.run(add_real_account())
        elif command == "list":
            list_accounts()
        elif command == "test" and len(sys.argv) > 2:
            asyncio.run(test_account(sys.argv[2]))
        else:
            print("Usage:")
            print("  python add_real_account.py add    - Add new account")
            print("  python add_real_account.py list   - List all accounts")
            print("  python add_real_account.py test <username> - Test account")
    else:
        print("🎵 TikTok SMM Panel - Account Management")
        print("=" * 50)
        print("Commands:")
        print("  python add_real_account.py add    - Add new account")
        print("  python add_real_account.py list   - List all accounts")
        print("  python add_real_account.py test <username> - Test account")
        print("=" * 50)

if __name__ == "__main__":
    main() 