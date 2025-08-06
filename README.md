# 🎵 TikTok SMM Panel Backend

A complete TikTok SMM (Social Media Marketing) Panel with real TikTok API integration, multiple account management, and web interface.

## 🚀 Features

- ✅ **Real TikTok API Integration** - Uses actual TikTok endpoints
- ✅ **Multiple Account Management** - Add and manage multiple TikTok accounts
- ✅ **Bulk Actions** - Like, comment, follow, share with multiple accounts
- ✅ **Web Interface** - User-friendly web interface for easy management
- ✅ **Account Health Monitoring** - Monitor account performance and health
- ✅ **Rate Limiting** - Respects TikTok's rate limits
- ✅ **Secure Authentication** - JWT-based user authentication
- ✅ **Background Jobs** - Queue system for bulk operations

## 📋 Quick Start

### 1. Setup Environment
```bash
# Create conda environment
conda create -n tiktok python=3.10
conda activate tiktok

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the Application
```bash
# Start both backend and interface servers
python start_interface.py

# Or start manually:
# Terminal 1: Backend
conda run -n tiktok uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Interface
python serve_interface.py
```

### 3. Access the Application
- **Web Interface**: http://localhost:8082/interface.html
- **API Documentation**: http://localhost:8000/docs
- **Login**: admin/admin123

## 🛠️ Account Management

### Adding TikTok Accounts

1. **Get TikTok Cookies**:
   - Open TikTok in browser
   - Login to your account
   - Open Developer Tools (F12)
   - Go to Application/Storage → Cookies
   - Copy these cookies:
   ```json
   {
     "sessionid": "your_session_id",
     "tt_chain_token": "your_chain_token",
     "msToken": "your_ms_token",
     "ttwid": "your_ttwid"
   }
   ```

2. **Add Account**:
   ```bash
   python add_real_account.py add
   ```

3. **Monitor Accounts**:
   ```bash
   # List all accounts
   python add_real_account.py list

   # Check account health
   python account_monitor.py health

   # Test specific account
   python add_real_account.py test username
   ```

## 🎯 Using Multiple Accounts

### Web Interface Method
1. Login to http://localhost:8082/interface.html
2. Add multiple TikTok accounts
3. Configure bulk actions:
   - Video URL
   - Action type (like, comment, follow, share)
   - Number of actions (1-100)
   - Delay between actions (5-60 seconds)
4. Execute - system automatically uses multiple accounts

### API Method
```bash
# Bulk like with multiple accounts
curl -X POST "http://localhost:8000/api/v1/actions/bulk" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action_type": "like",
    "target_urls": ["https://www.tiktok.com/@user/video/1234567890"],
    "delay_between_actions": 10,
    "max_actions_per_account": 5
  }'
```

## 📊 Account Health Monitoring

### Health Status Levels
- 🟢 **Excellent**: 80%+ success rate, under daily limit
- 🟡 **Good**: 60-80% success rate, under daily limit
- 🟠 **Fair**: 40-60% success rate, needs monitoring
- 🔴 **Poor**: <40% success rate, needs attention

### Monitoring Commands
```bash
# Check all accounts
python account_monitor.py health

# Get account pool for specific action
python account_monitor.py pool like 10
python account_monitor.py pool comment 5
python account_monitor.py pool follow 8
```

## 📈 Performance Guidelines

### Account Pool Sizing
| Action Type | Recommended Pool | Success Rate Target |
|-------------|------------------|-------------------|
| **Like** | 10-20 accounts | 60%+ |
| **Comment** | 5-10 accounts | 70%+ |
| **Follow** | 8-15 accounts | 50%+ |
| **Share** | 5-8 accounts | 60%+ |

### Rate Limiting
| Account Type | Daily Limit | Actions per Hour | Delay |
|-------------|------------|-----------------|-------|
| **New Account** | 10-15 | 2-3 | 30-60s |
| **Established** | 20-30 | 5-8 | 15-30s |
| **Verified** | 30-50 | 8-12 | 10-20s |

## 🛡️ Safety & Best Practices

### Account Safety
- ✅ Use real TikTok accounts (not bots)
- ✅ Rotate accounts regularly
- ✅ Monitor account health
- ✅ Respect daily action limits
- ✅ Vary action patterns

### Warning Signs
- ❌ High failure rate (>40%)
- ❌ Account suspension
- ❌ Rate limit hits
- ❌ Cookie expiry

## 📁 Project Structure

```
tiktok_M/
├── app/                    # Main application
│   ├── api/               # API endpoints
│   ├── core/              # Security & encryption
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   ├── services/          # Business logic
│   └── utils/             # Utilities
├── interface.html         # Web interface
├── serve_interface.py     # Interface server
├── start_interface.py     # Quick start script
├── add_real_account.py    # Account management
├── account_monitor.py     # Account monitoring
├── REAL_TIKTOK_GUIDE.md  # Real API guide
├── REAL_API_SUMMARY.md   # API implementation
└── requirements.txt       # Dependencies
```

## 🔧 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/me` - Get current user

### Account Management
- `GET /api/v1/accounts/` - List accounts
- `POST /api/v1/accounts/` - Add account
- `PUT /api/v1/accounts/{id}` - Update account
- `DELETE /api/v1/accounts/{id}` - Delete account

### Actions
- `POST /api/v1/actions/single` - Single action
- `POST /api/v1/actions/bulk` - Bulk actions
- `GET /api/v1/actions/history` - Action history

### Jobs
- `GET /api/v1/jobs/` - List jobs
- `POST /api/v1/jobs/` - Create job
- `GET /api/v1/jobs/{id}` - Get job status

## 🚀 Deployment

### Development
```bash
python start_interface.py
```

### Production
1. Set up environment variables
2. Use production database (PostgreSQL/MySQL)
3. Configure HTTPS
4. Set up monitoring and logging

## 📞 Support

### Troubleshooting
```bash
# Check account health
python account_monitor.py health

# Test specific account
python add_real_account.py test username

# Get account pool
python account_monitor.py pool like 5
```

### Common Issues
- **"Not enough healthy accounts"** - Add more accounts
- **"High failure rate"** - Check account status, refresh cookies
- **"Rate limit exceeded"** - Increase delays, use more accounts

## ⚠️ Important Notes

- **Real TikTok API**: This uses actual TikTok endpoints
- **Account Safety**: Use real accounts, respect rate limits
- **Legal Compliance**: Respect TikTok's Terms of Service
- **Ethical Use**: Use responsibly and ethically

---

**🎵 Your TikTok SMM Panel is ready for real TikTok actions!** 