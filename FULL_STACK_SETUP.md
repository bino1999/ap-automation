# Complete AP Automation Full-Stack Setup Guide

End-to-end setup for the entire AP Automation system (Backend + Frontend + Database).

**Estimated Time: 20 minutes**

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Development Environment                   │
│                                                               │
│  ┌──────────────┐      ┌──────────────────┐                 │
│  │  React/Next  │──────│  FastAPI Backend │                 │
│  │   Frontend   │      │   (Python)       │                 │
│  │  (port 3000) │      │  (port 8000)     │                 │
│  └──────────────┘      └──────────────────┘                 │
│        │                        │                             │
│        └────────────────────────┼─────────────────┐          │
│                                 │                 │          │
│                        ┌────────────────┐   ┌─────────────┐ │
│                        │  PostgreSQL DB │   │ Claude AI   │ │
│                        │  (port 5432)   │   │ (API Call)  │ │
│                        └────────────────┘   └─────────────┘ │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Prerequisites

### All Platforms
- ✅ 8GB RAM minimum (16GB recommended)
- ✅ 2GB free disk space
- ✅ Internet connection for API calls

### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install required tools
brew install python@3.11 postgresql node
```

### Linux (Ubuntu/Debian)
```bash
# Update package manager
sudo apt-get update

# Install required tools
sudo apt-get install -y python3.11 python3-pip postgresql nodejs npm
```

### Windows
Download and install:
1. [Python 3.11](https://www.python.org/downloads/)
2. [PostgreSQL 15](https://www.postgresql.org/download/windows/)
3. [Node.js 18 LTS](https://nodejs.org/)

---

## Step 1: PostgreSQL Database Setup

### macOS
```bash
# Start PostgreSQL service
brew services start postgresql

# Verify installation
psql --version

# Create database
createdb ap_automation_db

# Verify database was created
psql -l | grep ap_automation
```

### Linux
```bash
# Start PostgreSQL service
sudo systemctl start postgresql

# Verify installation
psql --version

# Switch to postgres user and create database
sudo -u postgres createdb ap_automation_db

# Verify
sudo -u postgres psql -l | grep ap_automation
```

### Windows
```powershell
# Verify installation (should open psql)
psql --version

# Create database
psql -U postgres -c "CREATE DATABASE ap_automation_db;"

# Verify
psql -U postgres -l | findstr ap_automation
```

---

## Step 2: Backend Setup

### 2a. Navigate to Backend Directory
```bash
cd ap-automation/backend
```

### 2b. Create Python Virtual Environment

**macOS/Linux:**
```bash
python3.11 -m venv venv
source venv/bin/activate
```

**Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

### 2c. Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 2d. Configure Environment

Copy the template and add your settings:
```bash
cp .env.example .env
```

Edit `.env` with your configuration:

**For Development (Basic Testing):**
```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/ap_automation_db

# API Keys
CLAUDE_API_KEY=your_anthropic_api_key_here

# Security
SECRET_KEY=your_super_secret_key_here

# Optional
DEBUG=true
ENVIRONMENT=development
```

**Get Your Claude API Key:**
1. Visit https://console.anthropic.com/
2. Click "API Keys" in sidebar
3. Create new key
4. Copy and paste into `.env`

### 2e. Initialize Database

```bash
# Creates all 14 tables defined in models/database.py
python -c "from models.database import Base, engine; Base.metadata.create_all(bind=engine)"

# Verify tables were created
psql ap_automation_db -c "\dt"
```

### 2f. Start Backend Server

```bash
# Make sure venv is activated
which python  # Should show venv path

# Start server (port 8000)
python -m uvicorn main:app --reload --port 8000

# Success output:
# ✓ Uvicorn running on http://127.0.0.1:8000
# ✓ Press Ctrl+C to stop
```

### 2g. Test Backend Health

Open new terminal:
```bash
# Test API health endpoint
curl http://localhost:8000/api/health

# Expected response:
# {"status":"ok","timestamp":"2024-01-15T10:30:45.123Z"}
```

✅ **Backend is running!**

---

## Step 3: Frontend Setup

### 3a. Navigate to Frontend Directory

Open new terminal:
```bash
cd ap-automation/frontend
```

### 3b. Install Frontend Dependencies

```bash
npm install
# This installs 15 packages (takes 1-2 minutes)
```

### 3c. Configure Environment

```bash
cp .env.example .env.local
```

Edit `.env.local`:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
APP_NAME=AP Automation
APP_VERSION=1.0.0
```

### 3d. Start Development Server

```bash
npm run dev

# Success output:
# ▲ Next.js 14.0.0
# - Local:        http://localhost:3000
# - Environments: .env.local
```

✅ **Frontend is running!**

---

## Step 4: Accessing the Application

### First-Time Login

1. Open browser: **http://localhost:3000**
2. Create account or login with demo credentials
3. Default credentials (if seeded):
   - Email: `test@example.com`
   - Password: `password`

### Dashboard
- See statistics dashboard
- View recent uploads
- Quick navigation to all features

### Upload PDF
1. Go to **Upload** page
2. Drag & drop PDF files (or click to select)
3. Max 5 files, max 50MB total
4. Wait for "✓ Complete" status
5. Click "View Results" or go to **Review**

### Review & Approve
1. Go to **Review** page
2. See all extracted records
3. Filter by status, confidence, vendor, account
4. Click to edit inline
5. Select rows and click "Approve Selected"
6. Records move to approved status

### Export
1. On **Review** page, click "📥 Export"
2. Downloads CSV file
3. Open in Excel/Sheets
4. Use for your accounting system

### Mapping Management
1. Go to **Mapping** page
2. Manage Vendor Master (add/edit vendors)
3. Manage Account Master (add/edit accounts)
4. Configure keyword rules (via API)

### Audit Trail
1. Go to **Audit** page
2. See all system changes
3. Filter by action type
4. View before/after values

---

## Typical Full Workflow

```
1. Backend Terminal:
   $ python -m uvicorn main:app --reload --port 8000
   
2. Frontend Terminal:
   $ npm run dev
   
3. Browser:
   → http://localhost:3000
   → Login with credentials
   → Upload PDF document
   → See extracted records
   → Approve records
   → Export as CSV
   
4. Result:
   ✓ PDF processed
   ✓ Records extracted via Claude AI
   ✓ Vendors/accounts matched
   ✓ Exported to accounting system
```

---

## Stopping Services

```bash
# Stop Backend (in backend terminal)
Ctrl + C

# Deactivate virtual environment
deactivate

# Stop Frontend (in frontend terminal)
Ctrl + C

# Stop PostgreSQL (optional, runs in background)
brew services stop postgresql  # macOS
sudo systemctl stop postgresql  # Linux
```

---

## Troubleshooting

### Database Connection Error

```
Error: psycopg2.OperationalError: could not connect to server
```

**Solution:**
```bash
# Verify PostgreSQL is running
brew services list  # macOS

# Verify database exists
createdb ap_automation_db

# Check .env DATABASE_URL is correct
# Format: postgresql://user:password@host:port/database
```

### Claude API Key Error

```
Error: AuthenticationError: Incorrect API key provided
```

**Solution:**
1. Go to https://console.anthropic.com/
2. Create new API key
3. Add to `.env`: `CLAUDE_API_KEY=sk-ant-xxxxx`
4. Restart backend

### Port Already in Use

```
Error: Address already in use
```

**Solution - Backend (port 8000):**
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>

# Or use different port
python -m uvicorn main:app --port 8001
```

**Solution - Frontend (port 3000):**
```bash
npm run dev -- -p 3001
```

### Module Not Found

```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
# Verify venv is activated
which python  # Should show venv path

# Reinstall packages
pip install -r requirements.txt
```

### CORS Error

```
Access to XMLHttpRequest blocked by CORS policy
```

**Solution:**
- Backend CORS is already configured in `main.py`
- Verify `NEXT_PUBLIC_API_URL` in frontend `.env.local`
- Format: `http://localhost:8000/api` (not `http://localhost:8000`)

### TypeScript Errors in Frontend

```
TS2305: Module has no exported member
```

**Solution:**
```bash
# Clear Node cache
rm -rf node_modules .next
npm install

# Run TypeScript checker
npm run type-check

# Restart dev server
npm run dev
```

---

## Next Steps

### Development
- ✅ Backend running
- ✅ Frontend running
- ✅ Database configured
- 📖 Read [backend/README.md](backend/README.md) for detailed API docs
- 📖 Read [frontend/README.md](frontend/README.md) for component guides
- 🧪 Add integration tests
- 🐳 Setup Docker compose (optional)

### Testing the System

```bash
# 1. Verify all services are running
curl http://localhost:8000/api/health  # Backend health
# Should return: {"status":"ok",...}

# 2. Test authentication
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'

# 3. Upload a test PDF
# (Use frontend UI at http://localhost:3000/upload)

# 4. Check extracted records
curl http://localhost:8000/api/records \
  -H "Authorization: Bearer <token>"
```

### Production Deployment

See deployment guides:
- **Backend**: [backend/README.md - Deployment](backend/README.md#deployment)
- **Frontend**: [frontend/README.md - Deployment](frontend/README.md#deployment)

### Environment Profiles

**Development** (.env):
```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/ap_automation_db
DEBUG=true
CLAUDE_API_KEY=sk-ant-xxxxx
```

**Production** (.env.prod):
```bash
DATABASE_URL=postgresql://produser:securepass@prod-db:5432/ap_automation
DEBUG=false
CLAUDE_API_KEY=sk-ant-xxxxx
ENVIRONMENT=production
```

---

## Quick Reference

### All Ports
| Service | Port | URL |
|---------|------|-----|
| Backend | 8000 | http://localhost:8000 |
| Frontend | 3000 | http://localhost:3000 |
| PostgreSQL | 5432 | localhost:5432 |

### Common Commands

```bash
# Backend
python -m uvicorn main:app --reload --port 8000

# Frontend
npm run dev

# Database
psql ap_automation_db -c "\dt"  # List tables
psql ap_automation_db          # Connect to DB

# Stop all services
Ctrl + C (from each terminal)
```

### Environment Variables

**Backend (.env):**
- `DATABASE_URL` - PostgreSQL connection string
- `CLAUDE_API_KEY` - Anthropic API key
- `SECRET_KEY` - JWT secret key
- See [backend/ENV_VARIABLES_GUIDE.md](backend/ENV_VARIABLES_GUIDE.md) for all 25 variables

**Frontend (.env.local):**
- `NEXT_PUBLIC_API_URL` - Backend API URL
- See [frontend/.env.example](frontend/.env.example) for all variables

---

## Support & Documentation

- **Backend API Reference**: See [backend/POSTMAN_TESTING_GUIDE.md](backend/POSTMAN_TESTING_GUIDE.md)
- **Frontend Components**: See [frontend/README.md](frontend/README.md)
- **Database Schema**: See [backend/models/database.py](backend/models/database.py)
- **Type Definitions**: See [frontend/types/index.ts](frontend/types/index.ts)

---

## Architecture Files Overview

```
ap-automation/
├── backend/
│   ├── main.py                      # FastAPI entry point
│   ├── config.py                    # Configuration (25 variables)
│   ├── models/
│   │   └── database.py              # SQLAlchemy models (14 tables)
│   ├── routers/                     # API endpoints (37 total)
│   │   ├── auth.py                  # Authentication
│   │   ├── documents.py             # PDF upload & management
│   │   ├── records.py               # Extracted record CRUD
│   │   ├── vendors.py               # Vendor master
│   │   ├── accounts.py              # Account master
│   │   └── audit.py                 # Audit trail
│   ├── services/                    # Business logic
│   │   ├── extraction.py            # Claude AI integration
│   │   ├── enrichment.py            # Vendor/account mapping
│   │   └── export.py                # CSV/Excel generation
│   ├── requirements.txt             # Python dependencies (28 packages)
│   ├── .env.example                 # Environment template
│   ├── README.md                    # Backend documentation
│   ├── QUICK_START.md               # Backend setup guide
│   ├── ENV_VARIABLES_GUIDE.md       # All 25 variables documented
│   ├── POSTMAN_TESTING_GUIDE.md     # 50+ API examples
│   └── IMPLEMENTATION_SUMMARY.md    # PRD compliance checklist
│
├── frontend/
│   ├── app/                         # Next.js App Router pages
│   │   ├── page.tsx                 # Login page (/)
│   │   ├── layout.tsx               # Root layout
│   │   ├── dashboard/page.tsx       # Dashboard
│   │   ├── upload/page.tsx          # Upload page
│   │   ├── review/page.tsx          # Review & approval
│   │   ├── mapping/page.tsx         # Vendor/account management
│   │   └── audit/page.tsx           # Audit log viewer
│   ├── components/                  # Reusable UI components (8 total)
│   ├── services/api.ts              # API client (40+ methods)
│   ├── store/index.ts               # Zustand state management
│   ├── types/index.ts               # TypeScript interfaces (24 total)
│   ├── config/constants.ts          # API endpoints & constants
│   ├── utils/formatters.ts          # Utility functions
│   ├── package.json                 # Dependencies (15 packages)
│   ├── tsconfig.json                # TypeScript config
│   ├── next.config.js               # Next.js production config
│   ├── tailwind.config.js           # Tailwind CSS theming
│   ├── .env.example                 # Environment template
│   ├── README.md                    # Frontend documentation
│   └── QUICK_START.md               # Frontend setup guide
│
├── FULL_STACK_SETUP.md              # This file
├── AP_Automation_PRD.docx           # Product specification
└── README.md                        # Project overview
```

---

**You now have a complete understanding of the AP Automation system!** 🚀

For detailed setup of individual components, see:
- [backend/QUICK_START.md](backend/QUICK_START.md)
- [frontend/QUICK_START.md](frontend/QUICK_START.md)
