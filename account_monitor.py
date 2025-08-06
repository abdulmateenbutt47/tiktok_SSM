#!/usr/bin/env python3
"""
Simple Account Monitor for Multiple TikTok Accounts
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from app.database import get_db
from app.models.tiktok_account import TikTokAccount
from app.models.action_log import ActionLog, ActionStatus

def get_account_health(account):
    """Get health status of an account"""
    db = next(get_db())
    
    try:
        # Check recent actions (last 24 hours)
        recent_actions = db.query(ActionLog).filter(
            ActionLog.account_id == account.id,
            ActionLog.created_at >= datetime.now() - timedelta(days=1)
        ).all()
        
        # Calculate success rate
        total_actions = len(recent_actions)
        successful_actions = len([a for a in recent_actions if a.success])
        success_rate = (successful_actions / total_actions * 100) if total_actions > 0 else 0
        
        # Check daily action limit
        daily_actions = account.daily_actions or 0
        action_limit = 20  # Conservative limit
        
        # Determine health status
        if success_rate >= 80 and daily_actions < action_limit:
            health_status = "🟢 Excellent"
        elif success_rate >= 60 and daily_actions < action_limit:
            health_status = "🟡 Good"
        elif success_rate >= 40:
            health_status = "🟠 Fair"
        else:
            health_status = "🔴 Poor"
        
        return {
            "username": account.username,
            "health_status": health_status,
            "success_rate": round(success_rate, 1),
            "daily_actions": daily_actions,
            "action_limit": action_limit,
            "is_active": account.is_active,
            "is_verified": account.is_verified,
            "total_actions": total_actions
        }
        
    except Exception as e:
        return {
            "username": account.username,
            "health_status": "🔴 Error",
            "error": str(e)
        }
    finally:
        db.close()

def monitor_all_accounts():
    """Monitor health of all accounts"""
    db = next(get_db())
    
    try:
        accounts = db.query(TikTokAccount).all()
        
        if not accounts:
            print("📭 No accounts found. Add some accounts first!")
            return
        
        print("📊 Account Health Monitor")
        print("=" * 60)
        
        healthy_count = 0
        total_count = len(accounts)
        
        for account in accounts:
            health = get_account_health(account)
            
            print(f"Account: @{health['username']}")
            print(f"  Status: {health['health_status']}")
            print(f"  Success Rate: {health['success_rate']}%")
            print(f"  Daily Actions: {health['daily_actions']}/{health['action_limit']}")
            print(f"  Active: {'✅' if health['is_active'] else '❌'}")
            print(f"  Verified: {'✅' if health['is_verified'] else '❌'}")
            print("-" * 40)
            
            if health['health_status'] in ["🟢 Excellent", "🟡 Good"]:
                healthy_count += 1
        
        print(f"\n📈 Summary:")
        print(f"  Total Accounts: {total_count}")
        print(f"  Healthy Accounts: {healthy_count}")
        print(f"  Health Rate: {(healthy_count/total_count*100):.1f}%")
        
    except Exception as e:
        print(f"❌ Error monitoring accounts: {e}")
    finally:
        db.close()

def get_account_pool(action_type=None, limit=None):
    """Get pool of healthy accounts for actions"""
    db = next(get_db())
    
    try:
        # Get all active accounts
        query = db.query(TikTokAccount).filter(TikTokAccount.is_active == True)
        accounts = query.all()
        
        if not accounts:
            print("❌ No active accounts found")
            return []
        
        # Filter by health
        healthy_accounts = []
        for account in accounts:
            health = get_account_health(account)
            
            # Filter based on action type
            if action_type == "like":
                if health["success_rate"] >= 60 and health["daily_actions"] < 15:
                    healthy_accounts.append(account)
            elif action_type == "comment":
                if health["success_rate"] >= 70 and health["daily_actions"] < 10:
                    healthy_accounts.append(account)
            elif action_type == "follow":
                if health["success_rate"] >= 50 and health["daily_actions"] < 8:
                    healthy_accounts.append(account)
            else:
                # For any action type, use accounts with 40%+ success rate
                if health["success_rate"] >= 40:
                    healthy_accounts.append(account)
        
        # Apply limit
        if limit:
            healthy_accounts = healthy_accounts[:limit]
        
        return healthy_accounts
        
    except Exception as e:
        print(f"❌ Error getting account pool: {e}")
        return []
    finally:
        db.close()

def show_account_pool(action_type=None, limit=None):
    """Show account pool for specific action"""
    accounts = get_account_pool(action_type, limit)
    
    if not accounts:
        print(f"❌ No healthy accounts found for {action_type or 'any action'}")
        return
    
    print(f"📋 Account Pool for {action_type or 'all actions'}:")
    print("=" * 50)
    
    for account in accounts:
        health = get_account_health(account)
        print(f"@{account.username} - {health['health_status']} ({health['success_rate']}%)")
    
    print(f"\n✅ Found {len(accounts)} healthy accounts")

def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "health":
            monitor_all_accounts()
        elif command == "pool":
            action_type = sys.argv[2] if len(sys.argv) > 2 else None
            limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
            show_account_pool(action_type, limit)
        else:
            print("Usage:")
            print("  python account_monitor.py health    - Monitor all accounts")
            print("  python account_monitor.py pool [action_type] [limit] - Get account pool")
    else:
        print("🎵 TikTok SMM Panel - Account Monitor")
        print("=" * 50)
        print("Commands:")
        print("  python account_monitor.py health    - Monitor all accounts")
        print("  python account_monitor.py pool [action_type] [limit] - Get account pool")
        print("=" * 50)
        print("Examples:")
        print("  python account_monitor.py pool like 10")
        print("  python account_monitor.py pool comment 5")
        print("  python account_monitor.py pool follow 8")

if __name__ == "__main__":
    main() 