# Quick Start Guide - AP Automation Backend

## 5-Minute Fast Setup

### Prerequisites
- Python 3.9+
- PostgreSQL 12+ (running locally)
- Visual Studio Code (optional)

### Step 1: Run Setup Script (2 minutes)

**On macOS/Linux:**
```bash
cd backend
chmod +x setup.sh
./setup.sh
```

**On Windows:**
```bash
cd backend
setup.bat
```

The script will:
- Create Python virtual environment
- Install dependencies
- Create .env file from template
- Verify installation

### Step 2: Configure Environment (2 minutes)

Edit `.env` file in your editor:

```bash
nano .env  # macOS/Linux
notepad .env  # Windows
```

**Minimum required settings:**

```env
# PostgreSQL - Create database first!
# CREATE DATABASE ap_automation_db;
DATABASE_URL=postgresql://postgres:password@localhost:5432/ap_automation_db

# Get from https://console.anthropic.com/
CLAUDE_API_KEY=sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX

# Generate with: openssl rand -hex 32
SECRET_KEY=your-random-secret-key-here
```

### Step 3: Start Backend (1 minute)

```bash
# Activate virtual environment (if not already)
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate  # Windows

# Start server
python main.py
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 4: Verify Installation

Open browser: **http://localhost:8000/docs**

You should see Swagger UI with all API endpoints.

---

## Database Setup

### Create PostgreSQL Database

**Option 1: Using psql**
```bash
psql -U postgres

postgres=# CREATE DATABASE ap_automation_db;
postgres=# \q
```

**Option 2: Using pgAdmin4**
1. Open pgAdmin 4
2. Right-click "Databases" → "Create" → "Database"
3. Name: `ap_automation_db`
4. Save

**Option 3: Docker (if you have Docker)**
```bash
docker run --name postgres-ap -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=ap_automation_db -p 5432:5432 -d postgres:15
```

Then: `DATABASE_URL=postgresql://postgres:password@localhost:5432/ap_automation_db`

---

## API Key Setup

### Get Claude API Key

1. Go to **https://console.anthropic.com/**
2. Sign up / Log in
3. Navigate to **"API Keys"** in sidebar
4. Click **"Create Key"**
5. Copy the key (starts with `sk-proj-`)
6. Add to `.env`: `CLAUDE_API_KEY=sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX`
7. Restart backend

### Verify API Key Works

```bash
curl -X GET http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "AP Automation API",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## Testing the API

### Option 1: Postman (recommended)

1. Download Postman from https://www.postman.com/downloads/
2. Import collection from `POSTMAN_TESTING_GUIDE.md`
3. Follow the testing workflow

**Quick test:**
```
GET http://localhost:8000/docs
```

### Option 2: cURL

```bash
# Health check
curl -X GET http://localhost:8000/health

# Root endpoint
curl -X GET http://localhost:8000/

# List vendors (should be empty initially)
curl -X GET http://localhost:8000/api/vendors
```

### Option 3: Python Script

```python
import requests

BASE_URL = "http://localhost:8000"

# Health check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# Output:
# {
#   "status": "healthy",
#   "service": "AP Automation API",
#   "version": "1.0.0",
#   "environment": "development"
# }
```

---

## Environment Variables Summary

See `ENV_VARIABLES_GUIDE.md` for complete details.

**Most important ones:**

| Variable | Example | Required |
|----------|---------|----------|
| `DATABASE_URL` | postgresql://postgres:password@localhost/ap_automation_db | YES |
| `CLAUDE_API_KEY` | sk-proj-xxxXXXxxxXXXxxxXXXxxxXXX | YES |
| `SECRET_KEY` | random-32-character-string | YES |
| `DEBUG` | false | NO (default: true) |
| `ALLOWED_ORIGINS` | http://localhost:3000 | NO |

---

## Project Structure

```
backend/
├── main.py                      ← Start here
├── config.py                    ← Configuration
├── schemas.py                   ← Request/response models
├── .env                         ← Your secrets (create from .env.example)
├── .env.example                 ← Template
├── requirements.txt             ← Dependencies
├── README.md                    ← Full documentation
├── setup.sh / setup.bat         ← Setup scripts
├── models/
│   └── database.py              ← Database models
├── routers/
│   ├── documents.py             ← PDF upload endpoints
│   ├── records.py               ← Data extraction endpoints
│   ├── vendors.py               ← Vendor master endpoints
│   ├── accounts.py              ← Account code endpoints
│   ├── audit.py                 ← Audit log endpoints
│   └── auth.py                  ← Authentication endpoints
├── services/
│   ├── extraction.py            ← Claude AI extraction
│   ├── enrichment.py            ← Vendor/account mapping
│   └── export.py                ← CSV/Excel export
├── prompts/
│   └── extraction_prompt.py     ← Claude system prompt
└── uploads/                     ← Uploaded PDFs (created at runtime)
```

---

## Common Issues & Solutions

### Error: "ModuleNotFoundError: No module named 'config'"
**Solution:** Ensure you're in the `backend/` directory, not root
```bash
cd backend
python main.py
```

### Error: "psycopg2.OperationalError: could not connect to server"
**Solution:** Check DATABASE_URL and verify PostgreSQL is running
```bash
# Check if PostgreSQL is running:
# macOS: brew services list | grep postgres
# Linux: sudo systemctl status postgresql
# Windows: Services → PostgreSQL

# Verify connection string:
# postgresql://[user]:[password]@[host]:[port]/[database]
```

### Error: "anthropic.AuthenticationError: Invalid API Key"
**Solution:** Verify CLAUDE_API_KEY is correct
```bash
# Check in .env file
grep CLAUDE_API_KEY .env

# Verify at https://console.anthropic.com/
```

### Error: "CORS error" in browser
**Solution:** Add your frontend URL to ALLOWED_ORIGINS in .env
```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Error: "Address already in use"
**Solution:** Port 8000 is occupied, use different port
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

---

## Next Steps

### 1. Set Up Frontend (when ready)
- Create React/Next.js frontend in `../frontend/`
- Follow `POSTMAN_TESTING_GUIDE.md` for API integration

### 2. Load Seed Data
- Add vendors to `vendor_master` table
- Add account codes to `account_master` table
- See Postman guide for endpoint examples

### 3. Upload Sample PDFs
- Test with real vendor statements
- Verify extraction accuracy
- Tune extraction prompt if needed

### 4. Production Deployment
- Change `DATABASE_URL` to production database
- Change `CLAUDE_API_KEY` to production API key
- Set `DEBUG=false`
- Generate new `SECRET_KEY`
- Use environment-specific `.env` file

---

## Useful Commands

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install new package
pip install package-name

# Freeze dependencies
pip freeze > requirements.txt

# Format code
black .

# Lint code
flake8 .

# Run tests
pytest

# Run specific test
pytest tests/test_extraction.py

# Check API docs
curl -X GET http://localhost:8000/openapi.json
```

---

## Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Complete backend documentation |
| `ENV_VARIABLES_GUIDE.md` | Environment variable reference |
| `POSTMAN_TESTING_GUIDE.md` | API endpoint testing guide |
| `setup.sh` | Automated setup script (Linux/macOS) |
| `setup.bat` | Automated setup script (Windows) |

---

## Support

For issues or questions:
1. Check `README.md` for detailed documentation
2. Review `ENV_VARIABLES_GUIDE.md` for configuration
3. Follow `POSTMAN_TESTING_GUIDE.md` for API testing
4. Check server logs for error messages

---

**All set! Your AP Automation backend is ready to go.** 🚀
